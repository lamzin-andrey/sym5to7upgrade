import asyncio
import os
from time_manager_agent import TimeManagerAgent
from live_log_agent import LiveLogAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_help import saveAutogenResponse, createToolsOllamaModelInfo
from autogen_agentchat.conditions import TextMentionTermination
from autogen_core.tools import FunctionTool
from symfony_upgrade_task_tools import *

#===CONFIG===
MODEL =  'symfony7.4-expert-model:latest'#  'gpt-4o' 'gpt-oss:20b'
TOKEN = 'ollama'
API_URL = 'http://127.0.0.1:21434/v1' #'https://bothub.chat/api/v2/openai/v1'
#API_URL = 'https://bothub.chat/api/v2/openai/v1'
TEMPERATURE = 0.1
TIMEOUT_SECONDS = 14400
MAX_RESPONSE_TOKENS = 4096
MAX_TURNS = 8
MODEL_INFO = createToolsOllamaModelInfo(MODEL, TOKEN)
STOP_WORD = "TERMINATE"
LIVE_LOG = "live_log.txt"

Sym5 = 'Symfony 5.0.2'
Sym7 = 'Symfony 7.4.5'
TARGET_FILE = '.env'
SYM7_URL = 'http://hello843.lan/sp/public'
DB_IP = '127.0.0.1'
DB_PORT = '3306'
DB_USER = 'root'
DB_PASSWORD = '123456'
DB_VERSION = '10.4'
#==/CONFIG===
async def main():
	try:
		
		if MODEL_INFO != None:
			print("MODEL_INFO != None\n")
		
		client = OpenAIChatCompletionClient(
			model = MODEL,
			api_key = TOKEN,
			base_url = API_URL,
			api_type = "openai",
			temperature = TEMPERATURE,
			timeout = TIMEOUT_SECONDS,
			max_tokens = MAX_RESPONSE_TOKENS,
			model_info = MODEL_INFO
		)
		# Внимание, промпт зависит от расширения!
		msg = f"""Ты - Оркестратор. Ты и твоя команда работаете над портированием кода Symfony 5.0.2 в Symfony 7.4.5.
Вы переносите по одному файлу из проекта {Sym5} в проект {Sym7} за подход.
Сейчас задача команды - перенести конфигурацию из файла {TARGET_FILE}.
Твоя задача:
1 Используя инструмент tool_get_order_file понять, какой по счёту файл вы переносите сегодня и учесть это при работе над следующими пунктами.
2 Используя твои знания о {Sym7} и о {Sym5} понять, нет ли в файле проекта {Sym5} такой конфигурации, которую невозможно перенести без изменений в конфигурацию {Sym7}. В {Sym7} мог измениться формат connection string для настроек мейлера или соединения с базой данных, или какие-то другие вещи. Ты как эксперт делаешь вывод: строку конфигурации можно перенести без изменений, или надо изменить, и на что именно.
3 Составить чёткий план для Исполнителя, какие строки существующей конфигурации можно перенести без изменений, а какие надо заменить (и на что именно).
4 Составить чёткий план для Тестировщика, как проверить корректность переноса конфигурации из .env. Рекомендуй новый экшен тестового контроллера, где он сравнит значения переменных с содержащимися в .env файле, подключится к базе данных и проверит успешность соединения. Подумай, что ещё нужно проверить.

Если Тестировщик сообщил об ошибках и это первая итерация сегодняшней работы, попроси Исполнителя переделать.
Если Тестировщик сообщил об ошибках и это не первая итерация сегодняшней работы, скорректируй свой план (верятно, он недостаточно точен) и попроси Исполнителя переделать.

Контент .env файла из проекта {Sym5} есть в ТЗ.
Для получения контента .env файла из проекта {Sym7} используй инструмент tool_read_sym7_file.

При необходимости ты можешь просматривать список файлов проекта {Sym5} используя tool_scan_sym5_project.
При необходимости ты можешь просматривать список файлов проекта {Sym7} используя tool_scan_sym7_project.
При необходимости ты можешь читать контент файлов из проектов используя tool_read_sym5_file и tool_read_sym7_file.
\n"""
		# TODO этот промпт будет формироваться topsystem

		msg += "\nОтвечай коротко и чётко."
		
		
		tool_get_order_file_ft = FunctionTool(tool_get_order_file, description="Возвращает данные: n - какой по счету файл из списка team сейчас обрабатывает, processedList - список уже обработанных файлов, unprocessedList - список ещё не обработанных файлов, total - сколько всего файлов")
		tool_read_sym5_file_ft = FunctionTool(tool_read_sym5_file, description=f"Возвращает контент файла из проекта {Sym5}")
		tool_read_sym7_file_ft = FunctionTool(tool_read_sym7_file, description=f"Возвращает контент файла из проекта {Sym7}")
		tool_scan_sym5_project_ft = FunctionTool(tool_scan_sym5_project, description=f"Возвращает список всех файлов из проекта {Sym5}")
		tool_scan_sym7_project_ft = FunctionTool(tool_scan_sym7_project, description=f"Возвращает список всех файлов из проекта {Sym7}")
		
		orchestrator = TimeManagerAgent(
			name = "Orchestrator",
			model_client = client,
			system_message = msg,
			tools = [tool_get_order_file_ft, tool_read_sym5_file_ft, tool_read_sym7_file_ft, tool_scan_sym5_project_ft, tool_scan_sym7_project_ft],
			stop_word = STOP_WORD,
			live_log_file = LIVE_LOG
		)
		
		tool_write_sym7_file_ft = FunctionTool(tool_write_sym7_file, description="Принимает аргументы filename и content. Сохраняет в filename контент  content.")
		tool_composer_ft = FunctionTool(tool_composer, description=f"Запускает композер в каталоге проекта {Sym7}. Возвращает массив, где 0 - выполненная команда, 1 - STDOUT, 2 - STDERR, 3 вычисленный на основе анализа STDOUT и STDERR флаг (1 - успешно, 2 - не успешно). Не подходит для использования интерактивных команд.")
		tool_bin_console_ft = FunctionTool(tool_bin_console, description=f"Запускает php bin/console ... в каталоге проекта {Sym7}. Возвращает массив, где 0 - выполненная команда, 1 - STDOUT, 2 - STDERR, 3 вычисленный на основе анализа STDOUT и STDERR флаг (1 - успешно, 2 - не успешно). Не подходит для использования интерактивных команд.")
		
		# Да, Исполнитель у нас довольно примитивный, но пусть будет
		#  Что если он возьмет и прервет чат? Пусть лучше наследуется от LiveLogAgent (TODO!)
		executor = LiveLogAgent(
			name = "Executor",
			model_client = client,
			system_message = f"""Ты - Исполнитель. Твоя задача изучить план Оркестратора по переносу контента файла из проекта {Sym5} в {Sym7} и внести изменения в файл проекта {Sym7}.
			Для чтения файлов используй tool_read_sym7_file, для записи tool_write_sym7_file. Добавь или отредактируй (если нужно) connection string для соединения с базой данных. 
			Параметры DB_HOST = `{DB_IP}`, DB_PORT = `{DB_PORT}`, DB_USER = `{DB_USER}`, DB_PASSWORD = `{DB_PASSWORD}`, DB_VERSION = `{DB_VERSION}`, DB_NAME = `b843`. Параметры соединения из файла проекта {Sym5} не нужны!
			При необходимости можешь использовать НЕ интерактивные команды composer с помощью tool_composer.
			При необходимости можешь запускать НЕ интерактивные команды php bin/console ... с помощью tool_bin_console.
			""",
			tools = [tool_read_sym7_file_ft, tool_write_sym7_file_ft, tool_composer_ft, tool_bin_console_ft],
			stop_word = STOP_WORD,
			live_log_file = LIVE_LOG
		)
		
		# TODO stop here
		tester = TimeManagerAgent(
			name = "Tester",
			model_client = client,
			# TODO не забудь рассказать ему о том, что он должен сохранить роут в списке, если запуск теста ок.
			# Подумай, что перенести в hard логику TimeManagerAgent (файл в процессе)
			system_message = f"""Ты - Тестировщик.
Задачи ты тестируешь, создавая в `src/Controller/Test` специальные контроллеры для каждого перенесенного Исполнителем файла.
Создав новый экшен ты потом вызываешь его `{SYM7_URL}/test/[new_action_name]` с помощью инструмента tool_request и анализируешь ответ, сравнивая его с ожидаемым. 
Создавая контроллер для тестирования и экшен не забудь проверить, нет ли их уже в проекте. Пересоздавать контроллер не нужно, но можно переписать экшен, если он уже существует.

Правила именования файлов тестовых контроллеров: 
1 Берется имя тестируемого файла и добавляется к нему префикс Test. Например, если Исполнитель перенес код `src/Controller/DefaultController.php`, имя теста будет `src/Controller/Test/TestDefaultControllerController.php`, а для файла `src/Service/BitReader` это будет `src/Controller/Test/TestBitReaderController.php`

2 Если имя файла начинается с точки, она меняется на `Dot`. Например, если Исполнитель перенёс конфигурацию из .env файла, имя теста будет `src/Controller/Test/TestDotEnvController`.

Правила именования экшенов тестового контроллера. Обычно их столько же, сколько и public методов в тестируемом файле. Напримера, в `src/Service/BitReader` всего один метод `get`, значит будет один экшен `testGet` и ассоциированный с ним роут `/test_bit_reader_test_get`.

Сегодня твоя задача:
1 Изучить план Оркестратора по тестированию успешности переноса контента файла {TARGET_FILE} из проекта {Sym5} в {Sym7}.

2 Нужно создать экшен в контроллере `TestDotEnvController` в котором протестируй все переменные из .env файла. Все переменные из файла проекта {Sym5} должны быть доступны в коде проекта {Sym7}. Также проверь возможность установить коннект к базе данных из контроллера.
			""",
			tools = [tool_read_sym7_file_ft, tool_write_sym7_file_ft],
			stop_word = STOP_WORD,
			live_log_file = LIVE_LOG
		)
		
		
		termination = TextMentionTermination(STOP_WORD)
		
		team = RoundRobinGroupChat(
			participants = [orchestrator, executor, tester],
			max_turns = MAX_TURNS,
			termination_condition=termination,
		)
		
		# Удаляем мусор, который может запутать агентов
		if os.path.exists(STDOUT_FILE):
			os.remove(STDOUT_FILE)
		if os.path.exists(STDERR_FILE):
			os.remove(STDERR_FILE)
		
		
		task = f"""
			ТЗ: Вы переносите контент файла конфигурации {TARGET_FILE} из проекта {Sym5} в проект {Sym7}.
Контент файла из проекта {Sym5}:
```.env
# In all environments, the following files are loaded if they exist,
# the latter taking precedence over the former:
#
#  * .env                contains default values for the environment variables needed by the app
#  * .env.local          uncommitted file with local overrides
#  * .env.$APP_ENV       committed environment-specific defaults
#  * .env.$APP_ENV.local uncommitted environment-specific overrides
#
# Real environment variables win over .env files.
#
# DO NOT DEFINE PRODUCTION SECRETS IN THIS FILE NOR IN ANY OTHER COMMITTED FILES.
#
# Run "composer dump-env prod" to compile .env files for production use (requires symfony/flex >=1.2).
# https://symfony.com/doc/current/best_practices/configuration.html#infrastructure-related-configuration

###> symfony/framework-bundle ###
APP_ENV=dev
APP_SECRET=e57fc02cbb2f77fe5c3eb082f5b881bd
#TRUSTED_PROXIES=127.0.0.0/8,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16
#TRUSTED_HOSTS='^localhost|example\.com$'
###< symfony/framework-bundle ###

###> doctrine/doctrine-bundle ###
# Format described at https://www.doctrine-project.org/projects/doctrine-dbal/en/latest/reference/configuration.html#connecting-using-a-url
# For an SQLite database, use: "sqlite:///%kernel.project_dir%/var/data.db"
# For a PostgreSQL database, use: "postgresql://db_user:db_password@127.0.0.1:5432/db_name?serverVersion=11&charset=utf8"
# IMPORTANT: You MUST configure your server version, either here or in config/packages/doctrine.yaml
#DATABASE_URL=mysql://db_user:db_password@127.0.0.1:3306/db_name?serverVersion=5.7
DATABASE_URL=mysql://root:123456@127.0.0.1:3306/b
###< doctrine/doctrine-bundle ###

###> symfony/mailer ###
# MAILER_DSN=smtp://localhost

site_admin_email=lamzin.an@gmail.com

###< symfony/mailer ###

YANDEX_CACHE=00000000000000

#net share lands vv


QIWI_PUBLIC_KEY=*****
QIWI_SECRET_KEY=*****
QIWI_PHONE=+******


SEND_EMAIL_ON=1

PHD_ADMIN_EMAIL=******@yandex.ru
SITE_URL_BEGIN=https://mh.loc
SITE_NAME=mh.loc
APP_PAGE_URL=/path/to/module
PHD_ADMIN_ROOT=/sp/public

WUSB_CATALOG_ROOT=/d/drive/d
WUSB_MAX_SPACE=1061158912 # 512 Mb

WUSB_WD_USR=lamzin.a.m.d
WUSB_WD_PWD=vyqpsothpppwzxqe
```
		"""

		response = await asyncio.wait_for(
			team.run(task = task),
			timeout = TIMEOUT_SECONDS,
		)
		
		saveAutogenResponse('report.txt', response, 'w', [orchestrator, executor, tester])
		# TODO commit нужен в NO-AI SySTeM
	except Exception as err:
		print(f"Error {err}\n")

if __name__ == "__main__":
	asyncio.run(main())
