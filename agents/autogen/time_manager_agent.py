from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
#from filereplace_task_tools import FileScanner, PROJECT_DIR
from autogen_help import saveAutogenResponse
from types import SimpleNamespace



class TimeManagerAgent(AssistantAgent):
	def __init__(self, name:str, model_client:OpenAIChatCompletionClient, system_message:str, tools:list, stop_word:str, live_log_file:str = None, rewrite_livelog_on_run:bool = True):
		self.live_log_file = live_log_file
		self.rewrite_livelog_on_run = rewrite_livelog_on_run
		self.last_message_text = ""
		self.stop_word = stop_word
		self.final_event = None
		if live_log_file and rewrite_livelog_on_run:
			with open(live_log_file, 'w', encoding = "UTF-8") as f:
				f.write("")
				f.close()
		# Вызываем конструктор родительского класса
		super().__init__(
			name = name,
			system_message = system_message,
			model_client = model_client,
			tools = tools
		)
		
	# Если в проекте есть незакомиченные изменения, 
		#  надо запустить тесты.
		#  Если тесты успешны, выходим (из чата), для этого вернём True
	def need_stop_chat(self)->bool:
		status = tool_git_get_status() # TODO import it!
		need_run_test = False
		# Если файлы изменены или добавлены новые, надо запускать тесты
		if (
				   str(status[1]).find('modified:') != -1
				or str(status[2]).find('modified:') != -1
				or str(status[1]).find('Untracked files:') != -1
				or str(status[2]).find('Untracked files:') != -1
				or str(status[1]).find('new file:') != -1
				or str(status[2]).find('new file:') != -1
			):
			need_run_test = True

		# Ещё ничего не изменено, не завершаем чат
		if need_run_test == False:
			return False

		basic_test_status = tool_run_basic_test() # TODO [3] == True if ok. Здесь скорее всего в [0] просто склейка STDIN + STDOUT + STDERR всех команд
		# TODO надо прежде доработать, чтобы Тестировщик пополнял файл testroutes.txt
		# Запускает все роуты из testroutes.txt, если хоть один вернул не 200 [3] = False
		web_test_status = tool_run_web_tests() # TODO [3] ==  True if ok
		
		return basic_test_status[3] and web_test_status[3]
		
			
	async def on_messages_stream(
		self,
		messages,
		cancellation_token
	):
		"""Process messages and stream the response.

		Args:
			messages: Sequence of messages to process
			cancellation_token: Token for cancelling operation

		Yields:
			Events, messages and final response during processing
		"""
		print(f"Событие on_messages_stream в {self.name}\n")
		if self.live_log_file != None:
			pseudo_response = SimpleNamespace()
			pseudo_response.messages = messages
			saveAutogenResponse(self.live_log_file, pseudo_response, 'a')
		
		# Логика выхода по условию.
		# Если в проекте есть незакомиченные изменения, 
		#  надо запустить тесты.
		#  Если тесты успешны, выходим
		
		# Начало старой логики завершения чата по условию
		if not self.need_stop_chat():
			print("Продолжайте, товарищи\n")
		else:
			print("Всё готово, выходим\n")
			if self.final_event is not None:
				print("Попробуем...\n")
				self.last_message_text = self.final_event.chat_message.content
				self.final_event.chat_message.content = self.stop_word
				yield self.final_event
				return
			# Сначала получаем ответ от родительского генератора
			final_event = None
			async for event in super().on_messages_stream(messages, cancellation_token):
				if event and hasattr(event, 'chat_message') and event.chat_message and hasattr(event.chat_message, 'content'):
					final_event = event
					print("Get event with content!\n")
					print(type(event).__name__)
					print(dir(event))
					break  # Берем первый эвент с chat_message.content
				else:
					print(type(event).__name__)
					print(dir(event))
		
			if final_event:
				print(f"First event has attribute content! `{final_event.chat_message.content}`\n")
				self.last_message_text = final_event.chat_message.content
				final_event.chat_message.content = self.stop_word
				print("Success!")
				yield final_event
				return
		# Конец логики завершения чата по условию
			
		# вызов родительского генератора
		async for event in super().on_messages_stream(messages, cancellation_token):
			# При необходимости можно фильтровать или модифицировать события
			if event and hasattr(event, 'chat_message') and event.chat_message and hasattr(event.chat_message, 'content'):
				print("Есть событие, попробуем переиспользовать")
				self.final_event = event
			yield event
		
