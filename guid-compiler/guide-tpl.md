Вот рабочий пример аутентификации в Symfony 7.4 с использованием `security-bundle`. Включает современный подход с JWT (JSON Web Token), как наиболее актуальный для REST API, а также покажу вариант с формой.

## 1. Установка и настройка

### Установка зависимостей:
```bash
composer require symfony/security-bundle
composer require lexik/jwt-authentication-bundle # для JWT
composer require symfony/maker-bundle --dev
# этот заканчивается с ошибкой!
#composer require gedmo/doctrine-extensions
```

### Настройка JWT (опционально, если используете JWT):
```bash
mkdir -p config/jwt
openssl genpkey -out config/jwt/private.pem -aes256 -algorithm rsa -pkeyopt rsa_keygen_bits:4096
openssl pkey -in config/jwt/private.pem -out config/jwt/public.pem -pubout
```

В Apache необходимо дать права на чтение ключа:
```bash
sudo chown -R www-data:www-data config/jwt/
```

или, если вы испольуете XAMPP:
```bash
sudo chown -R daemon:daemon config/jwt/
```

#### Подготовка Apache к JWT (опционально, если используете JWT в  Apache):
Добавить в .htaccess или php.ini (если там уже не настроено подобным образом).
`SetEnvIf Authorization "(.*)" HTTP_AUTHORIZATION=$1`
Это необходимо, чтобы заголовок Authorization "доходил" до скрипта аутентификации.

### Настройка соединения с базой данных, если оно ещё нее настроено:
Соединение с базой данных находится в .env файле.

# Настройки базы данных
```txt
DATABASE_URL="mysql://db_user:db_password@127.0.0.1:3306/db_name?serverVersion=8.0&charset=utf8mb4"
# Или для PostgreSQL:
# DATABASE_URL="postgresql://db_user:db_password@127.0.0.1:5432/db_name?serverVersion=15&charset=utf8"
# Или для SQLite:
# DATABASE_URL="sqlite:///%kernel.project_dir%/var/data.db"
```

Убедиться, что настройка выполнена верно можно запустив команду
` php bin/console doctrine:schema:update --force`
после создания первой сущности.



### `config/packages/security.yaml`:
```yaml
```

### `config/packages/doctrine.yaml`:
```yaml
```

## 2. Сущность и репозиторий User

### `src/Entity/User.php`:
```php

```

### `src/Repository/UserRepository.php`:
```php
```

## 3. Контроллер аутентификации

### `src/Controller/Api/AuthController.php` (для REST API):
```php
```

## 4. Контроллер для формы входа (если нужна HTML форма)

### `src/Controller/SecurityController.php`:
```php
```

## 5 Файлы формы

### `src/Form/RegistrationFormType.php`:
```php
```

## 6. Шаблоны форм

### `templates/security/login.html.twig`:
```twig

```

### `templates/security/register.html.twig`:
```twig
```

### `templates/security/profile.html.twig`:
```twig
```

## 7. Хендлеры аутентификации
В Symfony 7 больше не поддерживается хендлер события logout (success_handler: app.security.logout_handler).
Хендлеры успешного и неуспешного логина пока поддерживаются, но лучшая практика, это использование EventSubscriber.

### `src/EventListener/CustomLogoutSubscriber.php`
```php
```

### `src/EventListener/LoginFailureSubscriber.php`
```php
```

### `src/EventListener/LoginSuccessSubscriber.php`
```php
```



## 8. Тестирование API

### Пример запросов через cURL:

**Регистрация:**
```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "securepassword123",
    "firstName": "John",
    "lastName": "Doe"
  }'
```

**Логин:**
```bash
curl -X POST http://localhost:8000/api/logina \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "securepassword123"
  }'
```

**Получение данных профиля:**
```bash
curl -X GET http://localhost:8000/api/me \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## 8. Дополнительные настройки

### `config/routes/security.yaml`:
```yaml
api_login_check:
    path: /api/login_check
```

### Создание миграции и базы данных:
```bash
php bin/console make:migration
php bin/console doctrine:migrations:migrate
```

Этот пример покрывает:
1. **JWT аутентификацию** для REST API
2. **Форму логина** для веб-интерфейса
3. **Регистрацию пользователя**
4. **Проверку токена** через `/api/me`
5. **Валидацию данных**
6. **Безопасное хранение паролей**

Вы можете выбрать один из подходов (JWT для API или форму для веб) или использовать оба одновременно, как показано в примере.