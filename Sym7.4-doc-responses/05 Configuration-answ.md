Фрагмент документации сохранен. Я готов отвечать на вопросы по конфигурации Symfony, включая:

* **Структура конфигурационных файлов** (`config/`, `packages/`, `bundles.php`, `routes.yaml`, `services.yaml`)
* **Форматы конфигурации** (YAML, PHP, deprecation XML и Config Builder в 7.4)
* **Импорт конфигурационных файлов** с помощью `imports`
* **Параметры конфигурации** (`parameters`), их определение, использование (`%param%`) и валидация
* **Конфигурационные среды (environments)** (`dev`, `prod`, `test`), их загрузка и создание новых
* **Работа с переменными окружения (environment variables)**:
    * Синтаксис `%env(ENV_VAR)%`
    * Файлы `.env`, `.env.local`, `.env.<environment>`
    * Переопределение и приоритеты
    * Команды для отладки (`debug:dotenv`, `debug:container --env-vars`)
    * Загрузчики переменных окружения (`EnvVarLoaderInterface`)
* **Доступ к параметрам конфигурации** в контроллерах и сервисах (через `getParameter()`, инъекцию, `bind` или `ContainerBagInterface`)
* **Процессоры переменных окружения (env var processors)**
* **Секреты (encrypted environment variables)**
* **Производительность в production** (`composer dump-env prod`)

Спрашивайте, если что-то нужно уточнить или объяснить подробнее!