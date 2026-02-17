# Messenger: Sync & Queued Message Handling

Messenger provides a message bus with the ability to send messages and then handle them immediately in your application or send them through transports (e.g. queues) to be handled later. To learn more about it, read the Messenger component docs.

## Installation

In applications using Symfony Flex, run this command to install messenger:

```bash
composer require symfony/messenger
```

## Creating a Message & Handler

Messenger centers around two different classes that you'll create: (1) a message class that holds data and (2) a handler(s) class that will be called when that message is dispatched. The handler class will read the message class and perform one or more tasks.

There are no specific requirements for a message class, except that it can be serialized:

```php
// src/Message/SmsNotification.php
namespace App\Message;

class SmsNotification
{
    public function __construct(
        private string $content,
    ) {
    }

    public function getContent(): string
    {
        return $this->content;
    }
}
```

A message handler is a PHP callable, the recommended way to create it is to create a class that has the `AsMessageHandler` attribute and has an `__invoke()` method that's type-hinted with the message class (or a message interface):

```php
// src/MessageHandler/SmsNotificationHandler.php
namespace App\MessageHandler;

use App\Message\SmsNotification;
use Symfony\Component\Messenger\Attribute\AsMessageHandler;

#[AsMessageHandler]
class SmsNotificationHandler
{
    public function __invoke(SmsNotification $message)
    {
        // ... do some work - like sending an SMS message!
    }
}
```

You can also use the `#[AsMessageHandler]` attribute on individual class methods. You may use the attribute on as many methods in a single class as you like, allowing you to group the handling of multiple related types of messages.

Thanks to autoconfiguration and the `SmsNotification` type-hint, Symfony knows that this handler should be called when an `SmsNotification` message is dispatched. Most of the time, this is all you need to do. But you can also manually configure message handlers. To see all the configured handlers, run:

```bash
php bin/console debug:messenger
```

## Dispatching the Message

You're ready! To dispatch the message (and call the handler), inject the `messenger.default_bus` service (via the `MessageBusInterface`), like in a controller:

```php
// src/Controller/DefaultController.php
namespace App\Controller;

use App\Message\SmsNotification;
use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
use Symfony\Component\HttpFoundation\Response;
use Symfony\Component\Messenger\MessageBusInterface;

class DefaultController extends AbstractController
{
    public function index(MessageBusInterface $bus): Response
    {
        // will cause the SmsNotificationHandler to be called
        $bus->dispatch(new SmsNotification('Look! I created a message!'));

        // ...
    }
}
```

## Transports: Async/Queued Messages

By default, messages are handled as soon as they are dispatched. If you want to handle a message asynchronously, you can configure a transport. A transport is capable of sending messages (e.g. to a queueing system) and then receiving them via a worker. Messenger supports multiple transports.

If you want to use a transport that's not supported, check out the Enqueue's transport, which backs services like Kafka and Google Pub/Sub.

A transport is registered using a "DSN". Thanks to Messenger's Flex recipe, your `.env` file already has a few examples.

```env
# MESSENGER_TRANSPORT_DSN=amqp://guest:guest@localhost:5672/%2f/messages
# MESSENGER_TRANSPORT_DSN=doctrine://default
# MESSENGER_TRANSPORT_DSN=redis://localhost:6379/messages
```

Uncomment whichever transport you want (or set it in `.env.local`). See Messenger: Sync & Queued Message Handling for more details.

Next, in `config/packages/messenger.yaml`, let's define a transport called `async` that uses this configuration:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        transports:
            async: "%env(MESSENGER_TRANSPORT_DSN)%"

            # or expanded to configure more options
            #async:
            #    dsn: "%env(MESSENGER_TRANSPORT_DSN)%"
            #    options: []
```

## Routing Messages to a Transport

Now that you have a transport configured, instead of handling a message immediately, you can configure them to be sent to a transport:

```php
// src/Message/SmsNotification.php
namespace App\Message;

use Symfony\Component\Messenger\Attribute\AsMessage;

#[AsMessage('async')]
class SmsNotification
{
    // ...
}
```

> 7.2
> The `#[AsMessage]` attribute was introduced in Symfony 7.2.

Thanks to this, the `App\Message\SmsNotification` will be sent to the `async` transport and its handler(s) will not be called immediately. Any messages not matched under routing will still be handled immediately, i.e. synchronously.

If you configure routing with both YAML/XML/PHP configuration files and PHP attributes, the configuration always takes precedence over the class attribute. This behavior allows you to override routing on a per-environment basis.

When configuring the routing in separate YAML/XML/PHP files, you can use a partial PHP namespace like `'App\Message\*'` to match all the messages within the matching namespace. The only requirement is that the `'*'` wildcard has to be placed at the end of the namespace.

You may use `'*'` as the message class. This will act as a default routing rule for any message not matched under routing. This is useful to ensure no message is handled synchronously by default.

The only drawback is that `'*'` will also apply to the emails sent with the Symfony Mailer (which uses `SendEmailMessage` when Messenger is available). This could cause issues if your emails are not serializable (e.g. if they include file attachments as PHP resources/streams).

You can also route classes by their parent class or interface. Or send messages to multiple transports:

```php
// src/Message/SmsNotification.php
namespace App\Message;

use Symfony\Component\Messenger\Attribute\AsMessage;

#[AsMessage(['async', 'audit'])]
class SmsNotification
{
    // ...
}

// if you prefer, you can also apply multiple attributes to the message class
#[AsMessage('async')]
#[AsMessage('audit')]
class SmsNotification
{
    // ...
}
```

If you configure routing for both a child and parent class, both rules are used. E.g. if you have an `SmsNotification` object that extends from `Notification`, both the routing for `Notification` and `SmsNotification` will be used.

You can define and override the transport that a message is using at runtime by using the `TransportNamesStamp` on the envelope of the message. This stamp takes an array of transport name as its only argument. For more information about stamps, see Envelopes & Stamps.

## Doctrine Entities in Messages

If you need to pass a Doctrine entity in a message, it's better to pass the entity's primary key (or whatever relevant information the handler actually needs, like email, etc.) instead of the object (otherwise you might see errors related to the Entity Manager):

```php
// src/Message/NewUserWelcomeEmail.php
namespace App\Message;

class NewUserWelcomeEmail
{
    public function __construct(
        private int $userId,
    ) {
    }

    public function getUserId(): int
    {
        return $this->userId;
    }
}
```

Then, in your handler, you can query for a fresh object:

```php
// src/MessageHandler/NewUserWelcomeEmailHandler.php
namespace App\MessageHandler;

use App\Message\NewUserWelcomeEmail;
use App\Repository\UserRepository;
use Symfony\Component\Messenger\Attribute\AsMessageHandler;

#[AsMessageHandler]
class NewUserWelcomeEmailHandler
{
    public function __construct(
        private UserRepository $userRepository,
    ) {
    }

    public function __invoke(NewUserWelcomeEmail $welcomeEmail): void
    {
        $user = $this->userRepository->find($welcomeEmail->getUserId());

        // ... send an email!
    }
}
```

This guarantees the entity contains fresh data.

## Handling Messages Synchronously

If a message doesn't match any routing rules, it won't be sent to any transport and will be handled immediately. In some cases (like when binding handlers to different transports), it's easier or more flexible to handle this explicitly: by creating a `sync` transport and "sending" messages there to be handled immediately:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        transports:
            # ... other transports

            sync: 'sync://'

        routing:
            App\Message\SmsNotification: sync
```

## Creating your Own Transport

You can also create your own transport if you need to send or receive messages from something that is not supported. See How to Create Your own Messenger Transport.

## Consuming Messages (Running the Worker)

Once your messages have been routed, in most cases, you'll need to "consume" them. You can do this with the `messenger:consume` command:

```bash
php bin/console messenger:consume async

php bin/console messenger:consume async -vv
```

The first argument is the receiver's name (or service id if you routed to a custom service). By default, the command will run forever: looking for new messages on your transport and handling them. This command is called your "worker".

If you want to consume messages from all available receivers, you can use the command with the `--all` option:

```bash
php bin/console messenger:consume --all
```

> 7.1
> The `--all` option was introduced in Symfony 7.1.

When using `--all`, you can exclude specific receivers using the `--exclude-receivers` option (shortcut `-eq`):

```bash
php bin/console messenger:consume --all --exclude-receivers=async_priority_low --exclude-receivers=failed
```

> 7.4
> The `--exclude-receivers` option was introduced in Symfony 7.4.

The `--exclude-receivers` option can only be used together with `--all`. Also, you cannot exclude all receivers.

Messages that take a long time to process may be redelivered prematurely because some transports assume that an unacknowledged message is lost. To prevent this issue, use the `--keepalive` command option to specify an interval (in seconds; default value = 5) at which the message is marked as "in progress". This prevents the message from being redelivered until the worker completes processing it:

```bash
php bin/console messenger:consume --keepalive
```

This option is only available for the following transports: Beanstalkd, AmazonSQS, Doctrine and Redis.

> 7.2
> The `--keepalive` option was introduced in Symfony 7.2.

In a development environment and if you're using the Symfony CLI tool, you can configure workers to be automatically run along with the webserver. You can find more information in the Symfony CLI Workers documentation.

To properly stop a worker, throw an instance of `StopWorkerException`.

## Deploying to Production

On production, there are a few important things to think about:

* **Use a Process Manager like Supervisor or systemd to keep your worker(s) running**  
  You'll want one or more "workers" running at all times. To do that, use a process control system like Supervisor or systemd.
* **Don't Let Workers Run Forever**  
  Some services (like Doctrine's EntityManager) will consume more memory over time. So, instead of allowing your worker to run forever, use a flag like `messenger:consume --limit=10` to tell your worker to only handle 10 messages before exiting (then the process manager will create a new process). There are also other options like `--memory-limit=128M` and `--time-limit=3600`.
* **Stopping Workers That Encounter Errors**  
  If a worker dependency like your database server is down, or timeout is reached, you can try to add reconnect logic, or just quit the worker if it receives too many errors with the `--failure-limit` option of the `messenger:consume` command.
* **Restart Workers on Deploy**  
  Each time you deploy, you'll need to restart all your worker processes so that they see the newly deployed code. To do this, run `messenger:stop-workers` on deployment. This will signal to each worker that it should finish the message it's currently handling and should shut down gracefully. Then, the process manager will create new worker processes. The command uses the app cache internally - so make sure this is configured to use an adapter you like.
* **Use the Same Cache Between Deploys**  
  If your deploy strategy involves the creation of new target directories, you should set a value for the `cache.prefix_seed` configuration option in order to use the same cache namespace between deployments. Otherwise, the `cache.app` pool will use the value of the `kernel.project_dir` parameter as base for the namespace, which will lead to different namespaces each time a new deployment is made.

## Prioritized Transports

Sometimes certain types of messages should have a higher priority and be handled before others. To make this possible, you can create multiple transports and route different messages to them. For example:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        transports:
            async_priority_high:
                dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                options:
                    # queue_name is specific to the doctrine transport
                    queue_name: high

                    # for AMQP send to a separate exchange then queue
                    #exchange:
                    #    name: high
                    #queues:
                    #    messages_high: ~
                    # for redis try "group"
            async_priority_low:
                dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                options:
                    queue_name: low

        routing:
            'App\Message\SmsNotification': async_priority_low
            'App\Message\NewUserWelcomeEmail': async_priority_high
```

You can then run individual workers for each transport or instruct one worker to handle messages in a priority order:

```bash
php bin/console messenger:consume async_priority_high async_priority_low
```

The worker will always first look for messages waiting on `async_priority_high`. If there are none, then it will consume messages from `async_priority_low`.

## Limit Consuming to Specific Queues

Some transports (notably AMQP) have the concept of exchanges and queues. A Symfony transport is always bound to an exchange. By default, the worker consumes from all queues attached to the exchange of the specified transport. However, there are use cases to want a worker to only consume from specific queues.

You can limit the worker to only process messages from specific queue(s):

```bash
php bin/console messenger:consume my_transport --queues=fasttrack

php bin/console messenger:consume my_transport --queues=fasttrack1 --queues=fasttrack2
```

To allow using the `queues` option, the receiver must implement the `QueueReceiverInterface`.

## Checking the Number of Queued Messages Per Transport

Run the `messenger:stats` command to know how many messages are in the "queues" of some or all transports:

```bash
php bin/console messenger:stats

php bin/console messenger:stats my_transport_name other_transport_name

php bin/console messenger:stats --format=json
php bin/console messenger:stats my_transport_name other_transport_name --format=json
```

> 7.2
> The `format` option was introduced in Symfony 7.2.

In order for this command to work, the configured transport's receiver must implement `MessageCountAwareInterface`.

## Supervisor Configuration

Supervisor is a great tool to guarantee that your worker process(es) is always running (even if it closes due to failure, hitting a message limit or thanks to `messenger:stop-workers`). You can install it on Ubuntu, for example, via:

```bash
sudo apt-get install supervisor
```

Supervisor configuration files typically live in a `/etc/supervisor/conf.d` directory. For example, you can create a new `messenger-worker.conf` file there to make sure that 2 instances of `messenger:consume` are running at all times:

```ini
;/etc/supervisor/conf.d/messenger-worker.conf
[program:messenger-consume]
command=php /path/to/your/app/bin/console messenger:consume async --time-limit=3600
user=ubuntu
numprocs=2
startsecs=0
autostart=true
autorestart=true
startretries=10
process_name=%(program_name)s_%(process_num)02d
```

Change the `async` argument to use the name of your transport (or transports) and `user` to the Unix user on your server.

During a deployment, something might be unavailable (e.g. the database) causing the consumer to fail to start. In this situation, Supervisor will try `startretries` number of times to restart the command. Make sure to change this setting to avoid getting the command in a FATAL state, which will never restart again.

Each restart, Supervisor increases the delay by 1 second. For instance, if the value is 10, it will wait 1 sec, 2 sec, 3 sec, etc. This gives the service a total of 55 seconds to become available again. Increase the `startretries` setting to cover the maximum expected downtime.

If you use the Redis Transport, note that each worker needs a unique consumer name to avoid the same message being handled by multiple workers. One way to achieve this is to set an environment variable in the Supervisor configuration file, which you can then refer to in `messenger.yaml` (see the Redis section below):

```ini
environment=MESSENGER_CONSUMER_NAME=%(program_name)s_%(process_num)02d
```

Next, tell Supervisor to read your config and start your workers:

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start messenger-consume:*

sudo supervisorctl restart messenger-consume:*
```

See the Supervisor docs for more details.

## Graceful Shutdown

If you install the PCNTL PHP extension in your project, workers will handle the `SIGTERM` or `SIGINT` POSIX signals to finish processing their current message before terminating.

However, you might prefer to use different POSIX signals for graceful shutdown. You can override default ones by setting the `framework.messenger.stop_worker_on_signals` configuration option:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        stop_worker_on_signals:
            - SIGTERM
            - SIGINT
            - SIGUSR1
```

> 7.3
> Support for signals plain names in configuration was introduced in Symfony 7.3. Previously, you had to use the numeric values of signals as defined by the pcntl extension's predefined constants.

In some cases the `SIGTERM` signal is sent by Supervisor itself (e.g. stopping a Docker container having Supervisor as its entrypoint). In these cases you need to add a `stopwaitsecs` key to the program configuration (with a value of the desired grace period in seconds) in order to perform a graceful shutdown:

```ini
[program:x]
stopwaitsecs=20
```

## Systemd Configuration

While Supervisor is a great tool, it has the disadvantage that you need system access to run it. Systemd has become the standard on most Linux distributions, and has a good alternative called user services.

Systemd user service configuration files typically live in a `~/.config/systemd/user` directory. For example, you can create a new `messenger-worker.service` file. Or a `messenger-worker@.service` file if you want more instances running at the same time:

```ini
[Unit]
Description=Symfony messenger-consume %i

[Service]
ExecStart=php /path/to/your/app/bin/console messenger:consume async --time-limit=3600
# for Redis, set a custom consumer name for each instance
Environment="MESSENGER_CONSUMER_NAME=symfony-%n-%i"
Restart=always
RestartSec=30

[Install]
WantedBy=default.target
```

Now, tell systemd to enable and start one worker:

```bash
systemctl --user enable messenger-worker@1.service
systemctl --user start messenger-worker@1.service

systemctl --user enable messenger-worker@{1..20}.service
systemctl --user start messenger-worker@{1..20}.service
```

If you change your service config file, you need to reload the daemon:

```bash
systemctl --user daemon-reload
```

To restart all your consumers:

```bash
systemctl --user restart messenger-consume@*.service
```

The systemd user instance is only started after the first login of the particular user. Consumer often need to start on system boot instead. Enable lingering on the user to activate that behavior:

```bash
loginctl enable-linger <your-username>
```

Logs are managed by journald and can be worked with using the `journalctl` command:

```bash
journalctl -f --user-unit messenger-consume@11.service

journalctl -f --user-unit messenger-consume@*

journalctl -f _UID=$UID
```

See the systemd docs for more details.

You either need elevated privileges for the `journalctl` command, or add your user to the `systemd-journal` group:

```bash
sudo usermod -a -G systemd-journal <your-username>
```

## Stateless Worker

PHP is designed to be stateless, there are no shared resources across different requests. In HTTP context PHP cleans everything after sending the response, so you can decide to not take care of services that may leak memory.

On the other hand, it's common for workers to process messages sequentially in long-running CLI processes which don't finish after processing a single message. Beware about service states to prevent information and/or memory leakage as Symfony will inject the same instance of a service in all messages, preserving the internal state of the services.

However, certain Symfony services, such as the Monolog fingers crossed handler, leak by design. Symfony provides a service reset feature to solve this problem. When resetting the container automatically between two messages, Symfony looks for any services implementing `ResetInterface` (including your own services) and calls their `reset()` method so they can clean their internal state.

If a service is not stateless and you want to reset its properties after each message, then the service must implement `ResetInterface` where you can reset the properties in the `reset()` method.

If you don't want to reset the container, add the `--no-reset` option when running the `messenger:consume` command.

## Rate Limited Transport

Sometimes you might need to rate limit your message worker. You can configure a rate limiter on a transport (requires the RateLimiter component) by setting its `rate_limiter` option:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        transports:
            async:
                rate_limiter: your_rate_limiter_name
```

When a rate limiter is configured on a transport, it will block the whole worker when the limit is hit. You should make sure you configure a dedicated worker for a rate limited transport to avoid other transports to be blocked.

## Retries & Failures

If an exception is thrown while consuming a message from a transport it will automatically be re-sent to the transport to be tried again. By default, a message will be retried 3 times before being discarded or sent to the failure transport. Each retry will also be delayed, in case the failure was due to a temporary issue. All of this is configurable for each transport:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        transports:
            async_priority_high:
                dsn: '%env(MESSENGER_TRANSPORT_DSN)%'

                # default configuration
                retry_strategy:
                    max_retries: 3
                    # milliseconds delay
                    delay: 1000
                    # causes the delay to be higher before each retry
                    # e.g. 1 second delay, 2 seconds, 4 seconds
                    multiplier: 2
                    max_delay: 0
                    # applies randomness to the delay that can prevent the thundering herd effect
                    # the value (between 0 and 1.0) is the percentage of 'delay' that will be added/subtracted
                    jitter: 0.1
                    # override all of this with a service that
                    # implements Symfony\Component\Messenger\Retry\RetryStrategyInterface
                    # service: null
```

> 7.1
> The `jitter` option was introduced in Symfony 7.1.

Symfony triggers a `WorkerMessageRetriedEvent` when a message is retried so you can run your own logic.

Thanks to `SerializedMessageStamp`, the serialized form of the message is saved, which prevents to serialize it again if the message is later retried.

### Avoiding Retrying

Sometimes handling a message might fail in a way that you know is permanent and should not be retried. If you throw `UnrecoverableMessageHandlingException`, the message will not be retried.

Messages that will not be retried, will still show up in the configured failure transport. If you want to avoid that, consider handling the error yourself and let the handler successfully end.

### Forcing Retrying

Sometimes handling a message must fail in a way that you know is temporary and must be retried. If you throw `RecoverableMessageHandlingException`, the message will always be retried infinitely and `max_retries` setting will be ignored.

You can define a custom retry delay in milliseconds (e.g., to use the value from the `Retry-After` header in an HTTP response) by setting the `retryDelay` argument in the constructor of the `RecoverableMessageHandlingException`.

> 7.2
> The `retryDelay` argument and the `getRetryDelay()` method were introduced in Symfony 7.2.

## Saving & Retrying Failed Messages

If a message fails it is retried multiple times (`max_retries`) and then will be discarded. To avoid this happening, you can instead configure a `failure_transport`:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        # after retrying, messages will be sent to the "failed" transport
        failure_transport: failed

        transports:
            # ... other transports

            failed: 'doctrine://default?queue_name=failed'
```

In this example, if handling a message fails 3 times (default `max_retries`), it will then be sent to the `failed` transport. While you can use `messenger:consume failed` to consume this like a normal transport, you'll usually want to manually view the messages in the failure transport and choose to retry them:

```bash
php bin/console messenger:failed:show

php bin/console messenger:failed:show --max=10

php bin/console messenger:failed:show --class-filter='App\Message\MyMessage'

php bin/console messenger:failed:show --stats

php bin/console messenger:failed:show 20 -vv

php bin/console messenger:failed:retry -vv

php bin/console messenger:failed:retry 20 30 --force

php bin/console messenger:failed:remove 20

php bin/console messenger:failed:remove 20 30 --show-messages

php bin/console messenger:failed:remove --all

php bin/console messenger:failed:remove --class-filter='App\Message\MyMessage'
```

If the message fails again, it will be re-sent back to the failure transport due to the normal retry rules. Once the max retry has been hit, the message will be discarded permanently.

> 7.2
> The option to skip a message in the `messenger:failed:retry` command was introduced in Symfony 7.2

> 7.3
> The option to filter by a message class in the `messenger:failed:remove` command was introduced in Symfony 7.3.

### Multiple Failed Transports

Sometimes it is not enough to have a single, global failed transport configured because some messages are more important than others. In those cases, you can override the failure transport for only specific transports:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        # after retrying, messages will be sent to the "failed" transport
        # by default if no "failed_transport" is configured inside a transport
        failure_transport: failed_default

        transports:
            async_priority_high:
                dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                failure_transport: failed_high_priority

            # since no failed transport is configured, the one used will be
            # the global "failure_transport" set
            async_priority_low:
                dsn: 'doctrine://default?queue_name=async_priority_low'

            failed_default: 'doctrine://default?queue_name=failed_default'
            failed_high_priority: 'doctrine://default?queue_name=failed_high_priority'
```

If there is no `failure_transport` defined globally or on the transport level, the messages will be discarded after the number of retries.

The failed commands have an optional option `--transport` to specify the `failure_transport` configured at the transport level.

```bash
php bin/console messenger:failed:show --transport=failure_transport

php bin/console messenger:failed:retry 20 30 --transport=failure_transport --force

php bin/console messenger:failed:remove 20 --transport=failure_transport
```

## Transport Configuration

Messenger supports a number of different transport types, each with their own options. Options can be passed to the transport via a DSN string or configuration.

```env
# .env
MESSENGER_TRANSPORT_DSN=amqp://localhost/%2f/messages?auto_setup=false
```

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        transports:
            my_transport:
                dsn: "%env(MESSENGER_TRANSPORT_DSN)%"
                options:
                    auto_setup: false
```

Options defined under `options` take precedence over ones defined in the DSN.

### AMQP Transport

The AMQP transport uses the AMQP PHP extension to send messages to queues like RabbitMQ. Install it by running:

```bash
composer require symfony/amqp-messenger
```

The AMQP transport DSN may look like this:

```env
# .env
MESSENGER_TRANSPORT_DSN=amqp://guest:guest@localhost:5672/%2f/messages

# or use the AMQPS protocol
MESSENGER_TRANSPORT_DSN=amqps://guest:guest@localhost/%2f/messages
```

If you want to use TLS/SSL encrypted AMQP, you must also provide a CA certificate. Define the certificate path in the `amqp.cacert` PHP.ini setting (e.g. `amqp.cacert = /etc/ssl/certs`) or in the `cacert` parameter of the DSN (e.g `amqps://localhost?cacert=/etc/ssl/certs/`).

The default port used by TLS/SSL encrypted AMQP is 5671, but you can overwrite it in the `port` parameter of the DSN (e.g. `amqps://localhost?cacert=/etc/ssl/certs/&port=12345`).

By default, the transport will automatically create any exchanges, queues and binding keys that are needed. That can be disabled, but some functionality may not work correctly (like delayed queues). To not autocreate any queues, you can configure a transport with `queues: []`.

You can limit the consumer of an AMQP transport to only process messages from some queues of an exchange. See Messenger: Sync & Queued Message Handling.

The transport has a number of other options, including ways to configure the exchange, queues binding keys and more. See the documentation on Connection.

The transport has a number of options:

| Option | Default | Description |
|--------|---------|-------------|
| `auto_setup` | `true` | Whether the exchanges and queues should be created automatically during send / get. |
| `cacert` | | Path to the CA cert file in PEM format. |
| `cert` | | Path to the client certificate in PEM format. |
| `channel_max` | | Specifies highest channel number that the server permits. 0 means standard extension limit |
| `confirm_timeout` | | Timeout in seconds for confirmation; if none specified, transport will not wait for message confirmation. Note: 0 or greater seconds. May be fractional. |
| `connect_timeout` | | Connection timeout. Note: 0 or greater seconds. May be fractional. |
| `frame_max` | | The largest frame size that the server proposes for the connection, including frame header and end-byte. 0 means standard extension limit (depends on librabbimq default frame size limit) |
| `heartbeat` | | The delay, in seconds, of the connection heartbeat that the server wants. 0 means the server does not want a heartbeat. Note, librabbitmq has limited heartbeat support, which means heartbeats checked only during blocking calls. |
| `host` | | Hostname of the AMQP service |
| `key` | | Path to the client key in PEM format. |
| `login` | | Username to use to connect the AMQP service |
| `password` | | Password to use to connect to the AMQP service |
| `persistent` | `'false'` | Whether the connection is persistent |
| `port` | | Port of the AMQP service |
| `read_timeout` | | Timeout in for income activity. Note: 0 or greater seconds. May be fractional. |
| `retry` | | (no description available) |
| `sasl_method` | | (no description available) |
| `connection_name` | | For custom connection names (requires at least version 1.10 of the PHP AMQP extension) |
| `verify` | | Enable or disable peer verification. If peer verification is enabled then the common name in the server certificate must match the server name. Peer verification is enabled by default. |
| `vhost` | | Virtual Host to use with the AMQP service |
| `write_timeout` | | Timeout in for outcome activity. Note: 0 or greater seconds. May be fractional. |
| `delay[queue_name_pattern]` | `delay_%exchange_name%_%routing_key%_%delay%` | Pattern to use to create the queues |
| `delay[exchange_name]` | `delays` | Name of the exchange to be used for the delayed/retried messages |
| `queues[name][arguments]` | | Extra arguments |
| `queues[name][binding_arguments]` | | Arguments to be used while binding the queue. |
| `queues[name][binding_keys]` | | The binding keys (if any) to bind to this queue |
| `queues[name][flags]` | `AMQP_DURABLE` | Queue flags |
| `exchange[arguments]` | | Extra arguments for the exchange (e.g. alternate-exchange) |
| `exchange[default_publish_routing_key]` | | Routing key to use when publishing, if none is specified on the message |
| `exchange[flags]` | `AMQP_DURABLE` | Exchange flags |
| `exchange[name]` | | Name of the exchange. Use an empty string to use the default exchange. |
| `exchange[type]` | `fanout` | Type of exchange |

> 7.3
> Empty string support for `exchange[name]` was introduced in Symfony 7.3.

You can also configure AMQP-specific settings on your message by adding `AmqpStamp` to your Envelope:

```php
use Symfony\Component\Messenger\Bridge\Amqp\Transport\AmqpStamp;
// ...

$attributes = [];
$bus->dispatch(new SmsNotification(), [
    new AmqpStamp('custom-routing-key', AMQP_NOPARAM, $attributes),
]);
```

The AMQP transport automatically adds a `TransportMessageIdStamp` to messages when they are sent and received. This stamp tracks the AMQP message ID, which improves logging context when messages fail and are retried.

> 7.3
> The `TransportMessageIdStamp` support in the AMQP transport was introduced in Symfony 7.3.

The consumers do not show up in an admin panel as this transport does not rely on `\AmqpQueue::consume()` which is blocking. Having a blocking receiver makes the `--time-limit/--memory-limit` options of the `messenger:consume` command as well as the `messenger:stop-workers` command inefficient, as they all rely on the fact that the receiver returns immediately no matter if it finds a message or not. The consume worker is responsible for iterating until it receives a message to handle and/or until one of the stop conditions is reached. Therefore, the worker's stop logic cannot be reached if it is stuck in a blocking call.

If your application faces socket exceptions or high connection churn (shown by the rapid creation and deletion of connections), consider using AMQProxy. This tool works as a gateway between Symfony Messenger and AMQP server, maintaining stable connections and minimizing overheads (which also improves the overall performance).

### Doctrine Transport

The Doctrine transport can be used to store messages in a database table. Install it by running:

```bash
composer require symfony/doctrine-messenger
```

The Doctrine transport DSN may look like this:

```env
# .env
MESSENGER_TRANSPORT_DSN=doctrine://default
```

The format is `doctrine://<connection_name>`, in case you have multiple connections and want to use one other than the "default". The transport will automatically create a table named `messenger_messages`.

If you want to change the default table name, pass a custom table name in the DSN by using the `table_name` option:

```env
# .env
MESSENGER_TRANSPORT_DSN=doctrine://default?table_name=your_custom_table_name
```

Or, to create the table yourself, set the `auto_setup` option to `false` and generate a migration.

The transport has a number of options:

| Option | Default | Description |
|--------|---------|-------------|
| `table_name` | `messenger_messages` | Name of the table |
| `queue_name` | `default` | Name of the queue (a column in the table, to use one table for multiple transports) |
| `redeliver_timeout` | `3600` | Timeout before retrying a message that's in the queue but in the "handling" state (if a worker stopped for some reason, this will occur, eventually you should retry the message) - in seconds. Set `redeliver_timeout` to a greater value than your longest message duration. Otherwise, some messages will start a second time while the first one is still being handled. |
| `auto_setup` | | Whether the table should be created automatically during send / get. |

When using PostgreSQL, you have access to the following options to leverage the LISTEN/NOTIFY feature. This allow for a more performant approach than the default polling behavior of the Doctrine transport because PostgreSQL will directly notify the workers when a new message is inserted in the table.

| Option | Default | Description |
|--------|---------|-------------|
| `use_notify` | `true` | Whether to use LISTEN/NOTIFY. |
| `check_delayed_interval` | `60000` | The interval to check for delayed messages, in milliseconds. Set to 0 to disable checks. |
| `get_notify_timeout` | `0` | The length of time to wait for a response when calling `PDO::pgsqlGetNotify`, in milliseconds. |

The Doctrine transport supports the `--keepalive` option by periodically updating the `delivered_at` timestamp to prevent the message from being redelivered.

> 7.3
> Keepalive support was introduced in Symfony 7.3.

### Beanstalkd Transport

The Beanstalkd transport sends messages directly to a Beanstalkd work queue. Install it by running:

```bash
composer require symfony/beanstalkd-messenger
```

The Beanstalkd transport DSN may looks like this:

```env
# .env
MESSENGER_TRANSPORT_DSN=beanstalkd://localhost:11300?tube_name=foo&timeout=4&ttr=120

# If no port, it will default to 11300
MESSENGER_TRANSPORT_DSN=beanstalkd://localhost
```

The transport has a number of options:

| Option | Default | Description |
|--------|---------|-------------|
| `bury_on_reject` | `false` | When set to `true`, rejected messages are placed into a "buried" state in Beanstalkd instead of being deleted. |
| `timeout` | `0` | Message reservation timeout - in seconds. 0 will cause the server to immediately return either a response or a `TransportException` will be thrown. |
| `ttr` | `90` | The message time to run before it is put back in the ready queue - in seconds. |
| `tube_name` | `default` | Name of the queue |

> 7.3
> The `bury_on_reject` option was introduced in Symfony 7.3.

The Beanstalkd transport supports the `--keepalive` option by using Beanstalkd's `touch` command to periodically reset the job's `ttr`.

> 7.2
> Keepalive support was introduced in Symfony 7.2.

The Beanstalkd transport lets you set the priority of the messages being dispatched. Use the `BeanstalkdPriorityStamp` and pass a number to specify the priority (default = 1024; lower numbers mean higher priority):

```php
use App\Message\SomeMessage;
use Symfony\Component\Messenger\Stamp\BeanstalkdPriorityStamp;

$this->bus->dispatch(new SomeMessage('some data'), [
    // 0 = highest priority
    // 2**32 - 1 = lowest priority
    new BeanstalkdPriorityStamp(0),
]);
```

> 7.3
> `BeanstalkdPriorityStamp` support was introduced in Symfony 7.3.

### Redis Transport

The Redis transport uses streams to queue messages. This transport requires the Redis PHP extension (>=4.3) and a running Redis server (^5.0). Install it by running:

```bash
composer require symfony/redis-messenger
```

The Redis transport DSN may looks like this:

```env
# .env
MESSENGER_TRANSPORT_DSN=redis://localhost:6379/messages
# Full DSN Example
MESSENGER_TRANSPORT_DSN=redis://password@localhost:6379/messages/symfony/consumer?auto_setup=true&serializer=1&stream_max_entries=0&dbindex=0
# Redis Cluster Example
MESSENGER_TRANSPORT_DSN=redis://host-01:6379,redis://host-02:6379,redis://host-03:6379,redis://host-04:6379
# Unix Socket Example
MESSENGER_TRANSPORT_DSN=redis:///var/run/redis.sock
# TLS Example
MESSENGER_TRANSPORT_DSN=rediss://localhost:6379/messages
# Multiple Redis Sentinel Hosts Example
MESSENGER_TRANSPORT_DSN=redis:?host[redis1:26379]&host[redis2:26379]&host[redis3:26379]&sentinel_master=db
```

A number of options can be configured via the DSN or via the `options` key under the transport in `messenger.yaml`:

| Option | Default | Description |
|--------|---------|-------------|
| `stream` | `messages` | The Redis stream name |
| `group` | `symfony` | The Redis consumer group name |
| `consumer` | `consumer` | Consumer name used in Redis. Allows setting an explicit consumer name identifier. Recommended in environments with multiple workers to prevent duplicate message processing. Typically set via an environment variable. |
| `auto_setup` | `true` | Whether to create the Redis group automatically |
| `auth` | | The Redis password |
| `delete_after_ack` | `true` | If true, messages are deleted automatically after processing them |
| `delete_after_reject` | `true` | If true, messages are deleted automatically if they are rejected |
| `lazy` | `false` | Connect only when a connection is really needed |
| `serializer` | `Redis::SERIALIZER_PHP` | How to serialize the final payload in Redis (the `Redis::OPT_SERIALIZER` option) |
| `stream_max_entries` | `0` | The maximum number of entries which the stream will be trimmed to. Set it to a large enough number to avoid losing pending messages |
| `redeliver_timeout` | `3600` | Timeout (in seconds) before retrying a pending message which is owned by an abandoned consumer (if a worker died for some reason, this will occur, eventually you should retry the message). |
| `claim_interval` | `60000` | Interval on which pending/abandoned messages should be checked for to claim - in milliseconds |
| `persistent_id` | `null` | String, if null connection is non-persistent. |
| `retry_interval` | `0` | Int, value in milliseconds |
| `read_timeout` | `0` | Float, value in seconds default indicates unlimited |
| `timeout` | `0` | Connection timeout. Float, value in seconds default indicates unlimited |
| `sentinel_master` | `null` | String, if null or empty Sentinel support is disabled |
| `redis_sentinel` | `null` | An alias of the `sentinel_master` option |
| `ssl` | `null` | Map of SSL context options for the TLS channel. This is useful for example to change the requirements for the TLS channel in tests. |

> 7.1
> The `redis_sentinel` option was introduced in Symfony 7.1.

There should never be more than one `messenger:consume` command running with the same combination of `stream`, `group` and `consumer`, or messages could end up being handled more than once. If you run multiple queue workers, consumer can be set to an environment variable, like `%env(MESSENGER_CONSUMER_NAME)%`, set by Supervisor (example below) or any other service used to manage the worker processes. In a container environment, the `HOSTNAME` can be used as the consumer name, since there is only one worker per container/host. If using Kubernetes to orchestrate the containers, consider using a StatefulSet to have stable names.

Set `delete_after_ack` to `true` (if you use a single group) or define `stream_max_entries` (if you can estimate how many max entries is acceptable in your case) to avoid memory leaks. Otherwise, all messages will remain forever in Redis.

The Redis transport supports the `--keepalive` option by using Redis's `XCLAIM` command to periodically reset the message's idle time to zero.

> 7.3
> Keepalive support was introduced in Symfony 7.3.

### In Memory Transport

The in-memory transport does not actually deliver messages. Instead, it holds them in memory during the request, which can be useful for testing. For example, if you have an `async_priority_normal` transport, you could override it in the test environment to use this transport:

```yaml
# config/packages/test/messenger.yaml
framework:
    messenger:
        transports:
            async_priority_normal: 'in-memory://'
```

Then, while testing, messages will not be delivered to the real transport. Even better, in a test, you can check that exactly one message was sent during a request:

```php
// tests/Controller/DefaultControllerTest.php
namespace App\Tests\Controller;

use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;
use Symfony\Component\Messenger\Transport\InMemory\InMemoryTransport;

class DefaultControllerTest extends WebTestCase
{
    public function testSomething(): void
    {
        $client = static::createClient();
        // ...

        $this->assertSame(200, $client->getResponse()->getStatusCode());

        /** @var InMemoryTransport $transport */
        $transport = $this->getContainer()->get('messenger.transport.async_priority_normal');
        $this->assertCount(1, $transport->getSent());
    }
}
```

The transport has a number of options:

| Option | Default | Description |
|--------|---------|-------------|
| `serialize` | `false` | Whether to serialize messages or not. This is useful to test an additional layer, especially when you use your own message serializer. |

All in-memory transports will be reset automatically after each test in test classes extending `KernelTestCase` or `WebTestCase`.

### Amazon SQS

The Amazon SQS transport is perfect for applications hosted on AWS. Install it by running:

```bash
composer require symfony/amazon-sqs-messenger
```

The SQS transport DSN may looks like this:

```env
# .env
MESSENGER_TRANSPORT_DSN=https://sqs.eu-west-3.amazonaws.com/123456789012/messages?access_key=AKIAIOSFODNN7EXAMPLE&secret_key=j17M97ffSVoKI0briFoo9a
MESSENGER_TRANSPORT_DSN=sqs://localhost:9494/messages?sslmode=disable
```

The transport will automatically create queues that are needed. This can be disabled by setting the `auto_setup` option to `false`.

Before sending or receiving a message, Symfony needs to convert the queue name into an AWS queue URL by calling the `GetQueueUrl` API in AWS. This extra API call can be avoided by providing a DSN which is the queue URL.

The transport has a number of options:

| Option | Default | Description |
|--------|---------|-------------|
| `access_key` | | AWS access key (must be urlencoded) |
| `account` | The owner of the credentials | Identifier of the AWS account |
| `auto_setup` | `true` | Whether the queue should be created automatically during send / get. |
| `buffer_size` | `9` | Number of messages to prefetch |
| `debug` | `false` | If true it logs all HTTP requests and responses (it impacts performance) |
| `delete_on_rejection` | `true` | If set to false, the message will not be deleted when rejected. Instead, its visibility will be changed so that SQS can handle retries |
| `endpoint` | `https://sqs.eu-west-1.amazonaws.com` | Absolute URL to the SQS service |
| `poll_timeout` | `0.1` | Wait for new message duration in seconds |
| `queue_name` | `messages` | Name of the queue |
| `queue_attributes` | | Attributes of a queue as per SQS CreateQueue API. Array of strings indexed by keys of `AsyncAws\Sqs\Enum\QueueAttributeName`. |
| `queue_tags` | | Cost allocation tags of a queue as per SQS CreateQueue API. Array of strings indexed by strings. |
| `region` | `eu-west-1` | Name of the AWS region |
| `retry_delay` | `0` | Used only when `delete_on_rejection` is false. Defines the visibility timeout (in seconds) that SQS should apply when a message is rejected |
| `secret_key` | | AWS secret key (must be urlencoded) |
| `session_token` | | AWS session token |
| `visibility_timeout` | Queue's configuration | Amount of seconds the message will not be visible (Visibility Timeout) |
| `wait_time` | `20` | Long polling duration in seconds |

> 7.3
> The `queue_attributes` and `queue_tags` options were introduced in Symfony 7.3.

> 7.4
> The `delete_on_rejection` and `retry_delay` options were introduced in Symfony 7.4.

The `wait_time` parameter defines the maximum duration Amazon SQS should wait until a message is available in a queue before sending a response. It helps reducing the cost of using Amazon SQS by eliminating the number of empty responses.

The `poll_timeout` parameter defines the duration the receiver should wait before returning null. It avoids blocking other receivers from being called.

If the queue name is suffixed by `.fifo`, AWS will create a FIFO queue. Use the stamp `AmazonSqsFifoStamp` to define the Message group ID and the Message deduplication ID.

Another possibility is to enable the `AddFifoStampMiddleware`. If your message implements `MessageDeduplicationAwareInterface`, the middleware will automatically add the `AmazonSqsFifoStamp` and set the Message deduplication ID. Additionally, if your message implements the `MessageGroupAwareInterface`, the middleware will automatically set the Message group ID of the stamp.

You can learn more about middlewares in the dedicated section.

FIFO queues don't support setting a delay per message, a value of `delay: 0` is required in the retry strategy settings.

The SQS transport supports the `--keepalive` option by using the `ChangeMessageVisibility` action to periodically update the `VisibilityTimeout` of the message.

> 7.2
> Keepalive support was introduced in Symfony 7.2.

## Serializing Messages

When messages are sent to (and received from) a transport, they're serialized using PHP's native `serialize()` & `unserialize()` functions. You can change this globally (or for each transport) to a service that implements `SerializerInterface`:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        serializer:
            default_serializer: messenger.transport.symfony_serializer
            symfony_serializer:
                format: json
                context: { }

        transports:
            async_priority_normal:
                dsn: # ...
                serializer: messenger.transport.symfony_serializer
```

The `messenger.transport.symfony_serializer` is a built-in service that uses the Serializer component and can be configured in a few ways. If you do choose to use the Symfony serializer, you can control the context on a case-by-case basis via the `SerializerStamp` (see Envelopes & Stamps).

When sending/receiving messages to/from another application, you may need more control over the serialization process. Using a custom serializer provides that control. See SymfonyCasts' message serializer tutorial for details.

## Closing Connections

When using a transport that requires a connection, you can close it by calling the `close()` method to free up resources in long-running processes.

This interface is implemented by the following transports: AmazonSQS, Amqp, and Redis. If you need to close a Doctrine connection, you can do so using middleware.

> 7.3
> The `CloseableTransportInterface` and its `close()` method were introduced in Symfony 7.3.

## Running Commands And External Processes

### Trigger a Command

It is possible to trigger any command by dispatching a `RunCommandMessage`. Symfony will take care of handling this message and execute the command passed to the `message` parameter:

```php
use Symfony\Component\Console\Messenger\RunCommandMessage;
use Symfony\Component\Messenger\MessageBusInterface;

class CleanUpService
{
    public function __construct(private readonly MessageBusInterface $bus)
    {
    }

    public function cleanUp(): void
    {
        // Long task with some caching...

        // Once finished, dispatch some clean up commands
        $this->bus->dispatch(new RunCommandMessage('app:my-cache:clean-up --dir=var/temp'));
        $this->bus->dispatch(new RunCommandMessage('cache:clear'));
    }
}
```

You can configure the behavior in the case of something going wrong during command execution. To do so, you can use the `throwOnFailure` and `catchExceptions` parameters when creating your instance of `RunCommandMessage`.

Once handled, the handler will return a `RunCommandContext` which contains many useful information such as the exit code or the output of the process. You can refer to the page dedicated on handler results for more information.

### Trigger An External Process

Messenger comes with a handy helper to run external processes by dispatching a message. This takes advantages of the Process component. By dispatching a `RunProcessMessage`, Messenger will take care of creating a new process with the parameters you passed:

```php
use Symfony\Component\Messenger\MessageBusInterface;
use Symfony\Component\Process\Messenger\RunProcessMessage;

class CleanUpService
{
    public function __construct(
        private readonly MessageBusInterface $bus,
    ) {
    }

    public function cleanUp(): void
    {
        $this->bus->dispatch(new RunProcessMessage(['rm', '-rf', 'var/log/temp/*'], cwd: '/my/custom/working-dir'));

        // ...
    }
}
```

If you want to use shell features such as redirections or pipes, use the static `fromShellCommandline()` factory method:

```php
use Symfony\Component\Messenger\MessageBusInterface;
use Symfony\Component\Process\Messenger\RunProcessMessage;

class CleanUpService
{
    public function __construct(
        private readonly MessageBusInterface $bus,
    ) {
    }

    public function cleanUp(): void
    {
        $this->bus->dispatch(RunProcessMessage::fromShellCommandline('echo "Hello World" > var/log/hello.txt'));

        // ...
    }
}
```

For more information, read the documentation about using features from the OS shell.

> 7.3
> The `RunProcessMessage::fromShellCommandline()` method was introduced in Symfony 7.3.

Once handled, the handler will return a `RunProcessContext` which contains many useful information such as the exit code or the output of the process. You can refer to the page dedicated on handler results for more information.

## Securing Messages with Signatures

When messages are sent to message queues, there is a potential security risk if an attacker injects forged payloads into the queue. Although message queues should be properly secured to prevent unauthorized access, Symfony adds an extra layer of protection by supporting message signing.

This is particularly important for handlers that execute commands or processes, which is why the `RunProcessHandler` has message signing enabled by default.

### Enabling Message Signing

To enable message signing for your handler, set the `sign` option to `true`:

```php
// src/MessageHandler/SmsNotificationHandler.php
namespace App\MessageHandler;

use App\Message\SmsNotification;
use Symfony\Component\Messenger\Attribute\AsMessageHandler;

#[AsMessageHandler(sign: true)]
class SmsNotificationHandler
{
    public function __invoke(SmsNotification $message): void
    {
        // ... handle message
    }
}
```

When signing is enabled:

* Messages are signed using an HMAC signature computed with your application's secret key (`kernel.secret` parameter).
* The signature is added to the message headers (`Body-Sign` and `Sign-Algo`) when the message is sent to a transport.
* When the message is received and decoded, the signature is automatically verified.
* If the signature is missing or invalid, an `InvalidMessageSignatureException` is thrown, and the message will not be handled.

> 7.4
> Message signing support was introduced in Symfony 7.4.

## Pinging A Webservice

Sometimes, you may need to regularly ping a webservice to get its status, e.g. is it up or down. It is possible to do so by dispatching a `PingWebhookMessage`:

```php
use Symfony\Component\HttpClient\Messenger\PingWebhookMessage;
use Symfony\Component\Messenger\MessageBusInterface;

class LivenessService
{
    public function __construct(private readonly MessageBusInterface $bus)
    {
    }

    public function ping(): void
    {
        // An HttpExceptionInterface is thrown on 3xx/4xx/5xx
        $this->bus->dispatch(new PingWebhookMessage('GET', 'https://example.com/status'));

        // Ping, but does not throw on 3xx/4xx/5xx
        $this->bus->dispatch(new PingWebhookMessage('GET', 'https://example.com/status', throw: false));

        // Any valid HttpClientInterface option can be used
        $this->bus->dispatch(new PingWebhookMessage('POST', 'https://example.com/status', [
            'headers' => [
                'Authorization' => 'Bearer ...'
            ],
            'json' => [
                'data' => 'some-data',
            ],
        ]));
    }
}
```

The handler will return a `ResponseInterface`, allowing you to gather and process information returned by the HTTP request.

## Getting Results from your Handlers

When a message is handled, the `HandleMessageMiddleware` adds a `HandledStamp` for each object that handled the message. You can use this to get the value returned by the handler(s):

```php
use Symfony\Component\Messenger\MessageBusInterface;
use Symfony\Component\Messenger\Stamp\HandledStamp;

$envelope = $messageBus->dispatch(new SomeMessage());

// get the value that was returned by the last message handler
$handledStamp = $envelope->last(HandledStamp::class);
$handledStamp->getResult();

// or get info about all of handlers
$handledStamps = $envelope->all(HandledStamp::class);
```

### Getting Results when Working with Command & Query Buses

The Messenger component can be used in CQRS architectures where command & query buses are central pieces of the application. Read Martin Fowler's article about CQRS to learn more and how to configure multiple buses.

As queries are usually synchronous and expected to be handled once, getting the result from the handler is a common need.

A `HandleTrait` exists to get the result of the handler when processing synchronously. It also ensures that exactly one handler is registered. The `HandleTrait` can be used in any class that has a `$messageBus` property:

```php
// src/Action/ListItems.php
namespace App\Action;

use App\Message\ListItemsQuery;
use App\MessageHandler\ListItemsQueryResult;
use Symfony\Component\Messenger\HandleTrait;
use Symfony\Component\Messenger\MessageBusInterface;

class ListItems
{
    use HandleTrait;

    // the parameter must be named $queryBus to trigger autowiring of the 'query.bus' service
    public function __construct(MessageBusInterface $queryBus)
    {
        // HandleTrait requires a property named $messageBus
        $this->messageBus = $queryBus;
    }

    public function __invoke(): void
    {
        $result = $this->query(new ListItemsQuery(/* ... */));

        // Do something with the result
        // ...
    }

    // Creating such a method is optional, but allows type-hinting the result
    private function query(ListItemsQuery $query): ListItemsQueryResult
    {
        return $this->handle($query);
    }
}
```

Therefore, you can use the trait to create command & query bus classes. For example, you could create a special `QueryBus` class and inject it wherever you need a query bus behavior instead of the `MessageBusInterface`:

```php
// src/MessageBus/QueryBus.php
namespace App\MessageBus;

use Symfony\Component\Messenger\Envelope;
use Symfony\Component\Messenger\HandleTrait;
use Symfony\Component\Messenger\MessageBusInterface;

class QueryBus
{
    use HandleTrait;

    // the parameter must be named $queryBus to trigger autowiring of the 'query.bus' service
    public function __construct(MessageBusInterface $queryBus)
    {
        // HandleTrait requires a property named $messageBus
        $this->messageBus = $queryBus;
    }

    /**
     * @param object|Envelope $query
     *
     * @return mixed The handler returned value
     */
    public function query($query): mixed
    {
        return $this->handle($query);
    }
}
```

You can also add new stamps when handling a message; they will be appended to the existing ones:

```php
$this->handle(new SomeMessage($data), [new SomeStamp(), new AnotherStamp()]);
```

> 7.3
> The `$stamps` parameter of the `handle()` method was introduced in Symfony 7.3.

## Customizing Handlers

### Manually Configuring Handlers

Symfony will normally find and register your handler automatically. But, you can also configure a handler manually - and pass it some extra config - while using `#AsMessageHandler` attribute or tagging the handler service with `messenger.message_handler`.

```php
// src/MessageHandler/SmsNotificationHandler.php
namespace App\MessageHandler;

use App\Message\OtherSmsNotification;
use App\Message\SmsNotification;
use Symfony\Component\Messenger\Attribute\AsMessageHandler;

#[AsMessageHandler(fromTransport: 'async', priority: 10)]
class SmsNotificationHandler
{
    public function __invoke(SmsNotification $message): void
    {
        // ...
    }
}
```

Possible options to configure with tags are:

| Option | Description |
|--------|-------------|
| `bus` | Name of the bus from which the handler can receive messages, by default all buses. |
| `from_transport` | Name of the transport from which the handler can receive messages, by default all transports. |
| `handles` | Type of messages (FQCN) that can be processed by the handler, only needed if can't be guessed by type-hint. |
| `method` | Name of the method that will process the message. |
| `priority` | Defines the order in which the handler is executed when multiple handlers can process the same message; those with higher priority run first. |
| `sign` | Whether messages handled by this handler should be cryptographically signed to prevent tampering. When enabled, messages are signed using HMAC with the application's secret key. Default: false. |

> 7.4
> The `sign` option was introduced in Symfony 7.4.

### Handling Multiple Messages

A single handler class can handle multiple messages. For that add the `#AsMessageHandler` attribute to all the handling methods:

```php
// src/MessageHandler/SmsNotificationHandler.php
namespace App\MessageHandler;

use App\Message\OtherSmsNotification;
use App\Message\SmsNotification;

class SmsNotificationHandler
{
    #[AsMessageHandler]
    public function handleSmsNotification(SmsNotification $message): void
    {
        // ...
    }

    #[AsMessageHandler]
    public function handleOtherSmsNotification(OtherSmsNotification $message): void
    {
        // ...
    }
}
```

## Transactional Messages: Handle New Messages After Handling is Done

A message handler can dispatch new messages while handling others, to either the same or a different bus (if the application has multiple buses). Any errors or exceptions that occur during this process can have unintended consequences, such as:

* If using the `DoctrineTransactionMiddleware` and a dispatched message throws an exception, then any database transactions in the original handler will be rolled back.
* If the message is dispatched to a different bus, then the dispatched message will be handled even if some code later in the current handler throws an exception.

### An Example RegisterUser Process

Consider an application with both a command and an event bus. The application dispatches a command named `RegisterUser` to the command bus. The command is handled by the `RegisterUserHandler` which creates a `User` object, stores that object to a database and dispatches a `UserRegistered` message to the event bus.

There are many handlers to the `UserRegistered` message, one handler may send a welcome email to the new user. We are using the `DoctrineTransactionMiddleware` to wrap all database queries in one database transaction.

**Problem 1:** If an exception is thrown when sending the welcome email, then the user will not be created because the `DoctrineTransactionMiddleware` will rollback the Doctrine transaction, in which the user has been created.

**Problem 2:** If an exception is thrown when saving the user to the database, the welcome email is still sent because it is handled asynchronously.

### `DispatchAfterCurrentBusMiddleware` Middleware

For many applications, the desired behavior is to only handle messages that are dispatched by a handler once that handler has fully finished. This can be done by using the `DispatchAfterCurrentBusMiddleware` and adding a `DispatchAfterCurrentBusStamp` stamp to the message Envelope:

```php
// src/Messenger/CommandHandler/RegisterUserHandler.php
namespace App\Messenger\CommandHandler;

use App\Entity\User;
use App\Messenger\Command\RegisterUser;
use App\Messenger\Event\UserRegistered;
use Doctrine\ORM\EntityManagerInterface;
use Symfony\Component\Messenger\Envelope;
use Symfony\Component\Messenger\MessageBusInterface;
use Symfony\Component\Messenger\Stamp\DispatchAfterCurrentBusStamp;

class RegisterUserHandler
{
    public function __construct(
        private MessageBusInterface $eventBus,
        private EntityManagerInterface $em,
    ) {
    }

    public function __invoke(RegisterUser $command): void
    {
        $user = new User($command->getUuid(), $command->getName(), $command->getEmail());
        $this->em->persist($user);

        // The DispatchAfterCurrentBusStamp marks the event message to be handled
        // only if this handler does not throw an exception.

        $event = new UserRegistered($command->getUuid());
        $this->eventBus->dispatch(
            (new Envelope($event))
                ->with(new DispatchAfterCurrentBusStamp())
        );

        // ...
    }
}
```

```php
// src/Messenger/EventSubscriber/WhenUserRegisteredThenSendWelcomeEmail.php
namespace App\Messenger\EventSubscriber;

use App\Entity\User;
use App\Messenger\Event\UserRegistered;
use Doctrine\ORM\EntityManagerInterface;
use Symfony\Component\Mailer\MailerInterface;
use Symfony\Component\Mime\RawMessage;

class WhenUserRegisteredThenSendWelcomeEmail
{
    public function __construct(
        private MailerInterface $mailer,
        private EntityManagerInterface $em,
    ) {
    }

    public function __invoke(UserRegistered $event): void
    {
        $user = $this->em->getRepository(User::class)->find($event->getUuid());

        $this->mailer->send(new RawMessage('Welcome '.$user->getFirstName()));
    }
}
```

This means that the `UserRegistered` message would not be handled until after the `RegisterUserHandler` had completed and the new `User` was persisted to the database. If the `RegisterUserHandler` encounters an exception, the `UserRegistered` event will never be handled. And if an exception is thrown while sending the welcome email, the Doctrine transaction will not be rolled back.

If `WhenUserRegisteredThenSendWelcomeEmail` throws an exception, that exception will be wrapped into a `DelayedMessageHandlingException`. Using `DelayedMessageHandlingException::getWrappedExceptions` will give you all exceptions that are thrown while handling a message with the `DispatchAfterCurrentBusStamp`.

The `dispatch_after_current_bus` middleware is enabled by default. If you're configuring your middleware manually, be sure to register `dispatch_after_current_bus` before `doctrine_transaction` in the middleware chain. Also, the `dispatch_after_current_bus` middleware must be loaded for all of the buses being used.

## Binding Handlers to Different Transports

Each message can have multiple handlers, and when a message is consumed all of its handlers are called. But you can also configure a handler to only be called when it's received from a specific transport. This allows you to have a single message where each handler is called by a different "worker" that's consuming a different transport.

Suppose you have an `UploadedImage` message with two handlers:

1. `ThumbnailUploadedImageHandler`: you want this to be handled by a transport called `image_transport`
2. `NotifyAboutNewUploadedImageHandler`: you want this to be handled by a transport called `async_priority_normal`

To do this, add the `from_transport` option to each handler. For example:

```php
// src/MessageHandler/ThumbnailUploadedImageHandler.php
namespace App\MessageHandler;

use App\Message\UploadedImage;

#[AsMessageHandler(fromTransport: 'image_transport')]
class ThumbnailUploadedImageHandler
{
    public function __invoke(UploadedImage $uploadedImage): void
    {
        // do some thumbnailing
    }
}
```

And similarly:

```php
// src/MessageHandler/NotifyAboutNewUploadedImageHandler.php
// ...

#[AsMessageHandler(fromTransport: 'async_priority_normal')]
class NotifyAboutNewUploadedImageHandler
{
    // ...
}
```

Then, make sure to "route" your message to both transports:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        transports:
            async_priority_normal: # ...
            image_transport: # ...

        routing:
            # ...
            'App\Message\UploadedImage': [image_transport, async_priority_normal]
```

That's it! You can now consume each transport:

```bash
php bin/console messenger:consume image_transport -vv

php bin/console messenger:consume async_priority_normal -vv
```

If a handler does not have `from_transport` config, it will be executed on every transport that the message is received from.

## Process Messages by Batches

You can declare "special" handlers which will process messages by batch. By doing so, the handler will wait for a certain amount of messages to be pending before processing them. The declaration of a batch handler is done by implementing `BatchHandlerInterface`. The `BatchHandlerTrait` is also provided in order to ease the declaration of these special handlers:

```php
use Symfony\Component\Messenger\Handler\Acknowledger;
use Symfony\Component\Messenger\Handler\BatchHandlerInterface;
use Symfony\Component\Messenger\Handler\BatchHandlerTrait;

class MyBatchHandler implements BatchHandlerInterface
{
    use BatchHandlerTrait;

    public function __invoke(MyMessage $message, ?Acknowledger $ack = null): mixed
    {
        return $this->handle($message, $ack);
    }

    private function process(array $jobs): void
    {
        foreach ($jobs as [$message, $ack]) {
            try {
                // Compute $result from $message...

                // Acknowledge the processing of the message
                $ack->ack($result);
            } catch (\Throwable $e) {
                $ack->nack($e);
            }
        }
    }

    // Optionally, you can override some of the trait methods, such as the
    // `getBatchSize()` method, to specify your own batch size...
    private function getBatchSize(): int
    {
        return 100;
    }
}
```

When the `$ack` argument of `__invoke()` is `null`, the message is expected to be handled synchronously. Otherwise, `__invoke()` is expected to return the number of pending messages. The `BatchHandlerTrait` handles this for you.

By default, pending batches are flushed when the worker is idle as well as when it is stopped.

## Extending Messenger

### Envelopes & Stamps

A message can be any PHP object. Sometimes, you may need to configure something extra about the message - like the way it should be handled inside AMQP or adding a delay before the message should be handled. You can do that by adding a "stamp" to your message:

```php
use Symfony\Component\Messenger\Envelope;
use Symfony\Component\Messenger\MessageBusInterface;
use Symfony\Component\Messenger\Stamp\DelayStamp;

public function index(MessageBusInterface $bus): void
{
    // wait 5 seconds before processing
    $bus->dispatch(new SmsNotification('...'), [
        new DelayStamp(5000),
    ]);

    // or explicitly create an Envelope
    $bus->dispatch(new Envelope(new SmsNotification('...'), [
        new DelayStamp(5000),
    ]));

    // ...
}
```

Internally, each message is wrapped in an `Envelope`, which holds the message and stamps. You can create this manually or allow the message bus to do it. There are a variety of different stamps for different purposes and they're used internally to track information about a message - like the message bus that's handling it or if it's being retried after failure.

### Default Stamps on Messages

> 7.4
> Default stamps were introduced in Symfony 7.4.

Messages can define their own default stamps when dispatched by implementing `DefaultStampsProviderInterface`.

This is useful when a message always requires the same stamps, such as a delay stamp or a routing stamp. Instead of providing these stamps at every dispatch call site, the message itself can declare them once:

```php
use Symfony\Component\Messenger\Message\DefaultStampsProviderInterface;
use Symfony\Component\Messenger\Stamp\DelayStamp;

class ExportReportMessage implements DefaultStampsProviderInterface
{
    public function getDefaultStamps(): array
    {
        // this stamp will be added automatically on dispatch
        return [new DelayStamp(1000)];
    }
}
```

When dispatching the message, default stamps are added only if no other stamp of the same class already exists on the envelope:

```php
// DelayStamp(1000) is added by default
$bus->dispatch(new ExportReportMessage());

// the explicit DelayStamp(500) overrides the default one
$bus->dispatch(
    new ExportReportMessage(),
    [new DelayStamp(500)]
);
```

### Middleware

What happens when you dispatch a message to a message bus depends on its collection of middleware and their order. By default, the middleware configured for each bus looks like this:

1. `add_bus_name_stamp_middleware` - adds a stamp to record which bus this message was dispatched into;
2. `dispatch_after_current_bus`- see Messenger: Sync & Queued Message Handling;
3. `failed_message_processing_middleware` - processes messages that are being retried via the failure transport to make them properly function as if they were being received from their original transport;
4. Your own collection of middleware;
5. `send_message` - if routing is configured for the transport, this sends messages to that transport and stops the middleware chain;
6. `handle_message` - calls the message handler(s) for the given message.

These middleware names are actually shortcut names. The real service ids are prefixed with `messenger.middleware.` (e.g. `messenger.middleware.handle_message`).

The middleware are executed when the message is dispatched but also again when a message is received via the worker (for messages that were sent to a transport to be handled asynchronously). Keep this in mind if you create your own middleware.

You can add your own middleware to this list, or completely disable the default middleware and only include your own.

If a middleware service is abstract, you can configure its constructor's arguments and a different instance will be created per bus.

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        buses:
            messenger.bus.default:
                # disable the default middleware
                default_middleware: false

                middleware:
                    # use and configure parts of the default middleware you want
                    - 'add_bus_name_stamp_middleware': ['messenger.bus.default']

                    # add your own services that implement Symfony\Component\Messenger\Middleware\MiddlewareInterface
                    - 'App\Middleware\MyMiddleware'
                    - 'App\Middleware\AnotherMiddleware'
```

If you have installed the MakerBundle, you can use the `make:messenger-middleware` command to bootstrap the creation of your own messenger middleware.

### Message Deduplication

> 7.3
> Message deduplication was introduced in Symfony 7.3.

Symfony provides a middleware to prevent the same message from being dispatched or processed multiple times using locks.

This behavior is enabled by adding a `DeduplicateStamp` to the message envelope. The middleware uses the stamp key to determine whether a message should be skipped:

```php
use Symfony\Component\Messenger\Stamp\DeduplicateStamp;

$message = new MyMessage($projectId);

// prevent processing multiple messages for the same project at the same time
$deduplicationKey = 'my_message.project.'.$projectId;

$bus->dispatch($message, [
    new DeduplicateStamp($deduplicationKey),
]);

// use the second argument to define the TTL of the lock (300 seconds by default)
new DeduplicateStamp($deduplicationKey, 3600),
```

The deduplication key is a business-level choice: it encodes what "same message" means for your application. It does not need to be globally unique, but it should identify when two messages should be considered duplicates (for example, using a project ID, an order ID, or a combination of relevant fields).

By default, deduplication applies while the message is in the queue and while it is being processed. The lock is released when processing finishes. If you want deduplication only while the message is queued, set the third argument to `true`:

```php
new DeduplicateStamp($deduplicationKey, 300, true)
```

In this mode, the lock is released as soon as the worker receives the message, so another message with the same key can be processed concurrently.

This middleware is automatically enabled when the Lock component is installed.

### Middleware for Doctrine

If you use Doctrine in your app, a number of optional middleware exist that you may want to use:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        buses:
            command_bus:
                middleware:
                    # each time a message is handled, the Doctrine connection
                    # is "pinged" and reconnected if it's closed. Useful
                    # if your workers run for a long time and the database
                    # connection is sometimes lost
                    - doctrine_ping_connection

                    # After handling, the Doctrine connection is closed,
                    # which can free up database connections in a worker,
                    # instead of keeping them open forever
                    - doctrine_close_connection

                    # logs an error when a Doctrine transaction was opened but not closed
                    - doctrine_open_transaction_logger

                    # wraps all handlers in a single Doctrine transaction
                    # handlers do not need to call flush() and an error
                    # in any handler will cause a rollback
                    - doctrine_transaction

                    # or pass a different entity manager to any
                    #- doctrine_transaction: ['custom']
```

### Other Middlewares

Add the `router_context` middleware if you need to generate absolute URLs in the consumer (e.g. render a template with links). This middleware stores the original request context (i.e. the host, the HTTP port, etc.) which is needed when building absolute URLs.

Add the `validation` middleware if you need to validate the message object using the Validator component before handling it. If validation fails, a `ValidationFailedException` will be thrown. The `ValidationStamp` can be used to configure the validation groups.

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        buses:
            command_bus:
                middleware:
                    - router_context
                    - validation
```

### Messenger Events

In addition to middleware, Messenger also dispatches several events. You can create an event listener to hook into various parts of the process. For each, the event class is the event name:

* `SendMessageToTransportsEvent`
* `MessageSentToTransportsEvent`
* `WorkerMessageFailedEvent`
* `WorkerMessageHandledEvent`
* `WorkerMessageReceivedEvent`
* `WorkerMessageRetriedEvent`
* `WorkerRateLimitedEvent`
* `WorkerRunningEvent`
* `WorkerStartedEvent`
* `WorkerStoppedEvent`

> 7.4
> The `MessageSentToTransportsEvent` event was introduced in Symfony 7.4.

The `MessageSentToTransportsEvent` event is dispatched only after a message was sent to at least one transport. If the message was sent to multiple transports, the event is dispatched only once.

### Additional Handler Arguments

It's possible to have messenger pass additional data to the message handler using the `HandlerArgumentsStamp`. Add this stamp to the envelope in a middleware and fill it with any additional data you want to have available in the handler:

```php
// src/Messenger/AdditionalArgumentMiddleware.php
namespace App\Messenger;

use Symfony\Component\Messenger\Envelope;
use Symfony\Component\Messenger\Middleware\MiddlewareInterface;
use Symfony\Component\Messenger\Middleware\StackInterface;
use Symfony\Component\Messenger\Stamp\HandlerArgumentsStamp;

final class AdditionalArgumentMiddleware implements MiddlewareInterface
{
    public function handle(Envelope $envelope, StackInterface $stack): Envelope
    {
        $envelope = $envelope->with(new HandlerArgumentsStamp([
            $this->resolveAdditionalArgument($envelope->getMessage()),
        ]));

        return $stack->next()->handle($envelope, $stack);
    }

    private function resolveAdditionalArgument(object $message): mixed
    {
        // ...
    }
}
```

Then your handler will look like this:

```php
// src/MessageHandler/SmsNotificationHandler.php
namespace App\MessageHandler;

use App\Message\SmsNotification;

final class SmsNotificationHandler
{
    public function __invoke(SmsNotification $message, mixed $additionalArgument)
    {
        // ...
    }
}
```

### Message Serializer For Custom Data Formats

If you receive messages from other applications, it's possible that they are not exactly in the format you need. Not all applications will return a JSON message with `body` and `headers` fields. In those cases, you'll need to create a new message serializer implementing the `SerializerInterface`. Let's say you want to create a message decoder:

```php
namespace App\Messenger\Serializer;

use Symfony\Component\Messenger\Envelope;
use Symfony\Component\Messenger\Transport\Serialization\SerializerInterface;

class MessageWithTokenDecoder implements SerializerInterface
{
    public function decode(array $encodedEnvelope): Envelope
    {
        try {
            // parse the data you received with your custom fields
            $data = $encodedEnvelope['data'];
            $data['token'] = $encodedEnvelope['token'];

            // other operations like getting information from stamps
        } catch (\Throwable $throwable) {
            // wrap any exception that may occur in the envelope to send it to the failure transport
            return new Envelope($throwable);
        }

        return new Envelope($data);
    }

    public function encode(Envelope $envelope): array
    {
        // this decoder does not encode messages, but you can implement it by returning
        // an array with serialized stamps if you need to send messages in a custom format
        throw new \LogicException('This serializer is only used for decoding messages.');
    }
}
```

The next step is to tell Symfony to use this serializer in one or more of your transports:

```yaml
# config/packages/messenger.yaml
framework:
    messenger:
        transports:
            my_transport:
                dsn: '%env(MY_TRANSPORT_DSN)%'
                serializer: 'App\Messenger\Serializer\MessageWithTokenDecoder'
```

## Multiple Buses, Command & Event Buses

Messenger gives you a single message bus service by default. But, you can configure as many as you want, creating "command", "query" or "event" buses and controlling their middleware.

A common architecture when building applications is to separate commands from queries. Commands are actions that do something and queries fetch data. This is called CQRS (Command Query Responsibility Segregation). See Martin Fowler's article about CQRS to learn more. This architecture could be used together with the Messenger component by defining multiple buses.

A command bus is a little different from a query bus. For example, command buses usually don't provide any results and query buses are rarely asynchronous. You can configure these buses and their rules by using middleware.

It might also be a good idea to separate actions from reactions by introducing an event bus. The event bus could have zero or more subscribers.

```yaml
framework:
    messenger:
        # The bus that is going to be injected when injecting MessageBusInterface
        default_bus: command.bus
        buses:
            command.bus:
                middleware:
                    - validation
                    - doctrine_transaction
            query.bus:
                middleware:
                    - validation
            event.bus:
                default_middleware:
                    enabled: true
                    # set "allow_no_handlers" to true (default is false) to allow having
                    # no handler configured for this bus without throwing an exception
                    allow_no_handlers: false
                    # set "allow_no_senders" to false (default is true) to throw an exception
                    # if no sender is configured for this bus
                    allow_no_senders: true
                middleware:
                    - validation
```

This will create three new services:

* `command.bus`: autowireable with the `MessageBusInterface` type-hint (because this is the `default_bus`);
* `query.bus`: autowireable with `MessageBusInterface $queryBus`;
* `event.bus`: autowireable with `MessageBusInterface $eventBus`.

### Restrict Handlers per Bus

By default, each handler will be available to handle messages on all of your buses. To prevent dispatching a message to the wrong bus without an error, you can restrict each handler to a specific bus using the `messenger.message_handler` tag:

```yaml
# config/services.yaml
services:
    App\MessageHandler\SomeCommandHandler:
        tags: [{ name: messenger.message_handler, bus: command.bus }]
```

This way, the `App\MessageHandler\SomeCommandHandler` handler will only be known by the `command.bus` bus.

You can also automatically add this tag to a number of classes by using the `_instanceof` service configuration. Using this, you can determine the message bus based on an implemented interface:

```yaml
# config/services.yaml
services:
    # ...

    _instanceof:
        # all services implementing the CommandHandlerInterface
        # will be registered on the command.bus bus
        App\MessageHandler\CommandHandlerInterface:
            tags:
                - { name: messenger.message_handler, bus: command.bus }

        # while those implementing QueryHandlerInterface will be
        # registered on the query.bus bus
        App\MessageHandler\QueryHandlerInterface:
            tags:
                - { name: messenger.message_handler, bus: query.bus }
```

### Debugging the Buses

The `debug:messenger` command lists available messages & handlers per bus. You can also restrict the list to a specific bus by providing its name as an argument.

```bash
php bin/console debug:messenger
```

### Redispatching a Message

If you want to redispatch a message (using the same transport and envelope), create a new `RedispatchMessage` and dispatch it through your bus. Reusing the same `SmsNotification` example shown earlier:

```php
// src/MessageHandler/SmsNotificationHandler.php
namespace App\MessageHandler;

use App\Message\SmsNotification;
use Symfony\Component\Messenger\Attribute\AsMessageHandler;
use Symfony\Component\Messenger\Message\RedispatchMessage;
use Symfony\Component\Messenger\MessageBusInterface;

#[AsMessageHandler]
class SmsNotificationHandler
{
    public function __construct(private MessageBusInterface $bus)
    {
    }

    public function __invoke(SmsNotification $message): void
    {
        // do something with the message
        // then redispatch it based on your own logic

        if ($needsRedispatch) {
            $this->bus->dispatch(new RedispatchMessage($message));
        }
    }
}
```

The built-in `RedispatchMessageHandler` will take care of this message to redispatch it through the same bus it was dispatched at first. You can also use the second argument of the `RedispatchMessage` constructor to provide transports to use when redispatching the message.
