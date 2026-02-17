# Console Commands

*Edit this page*

The Symfony framework provides lots of commands through the `bin/console` script (e.g. the well-known `bin/console cache:clear` command). These commands are created with the Console component. You can also use it to create your own commands.

## Running Commands

Each Symfony application comes with a large set of commands. You can use the `list` command to view all available commands in the application:

```bash
php bin/console list
...
```

**Output:**
```
Available commands:
  about             Display information about the current project
  completion        Dump the shell completion script
  help              Display help for a command
  list              List commands
 assets
  assets:install    Install bundle's web assets under a public directory
 cache
  cache:clear       Clear the cache
...
```

`list` is the default command, so running `php bin/console` is the same.

If you find the command you need, you can run it with the `--help` option to view the command's documentation:

```bash
php bin/console assets:install --help
```

`--help` is one of the built-in global options from the Console component, which are available for all commands, including those you can create. To learn more about them, you can read [this section](link-to-section).

### APP_ENV & APP_DEBUG

Console commands run in the environment defined in the `APP_ENV` variable of the `.env` file, which is `dev` by default. It also reads the `APP_DEBUG` value to turn "debug" mode on or off (it defaults to `1`, which is on).

To run the command in another environment or debug mode, edit the value of `APP_ENV` and `APP_DEBUG`. You can also define this env vars when running the command, for instance:

```bash
APP_ENV=prod php bin/console cache:clear
```

## Console Completion

If you are using the Bash, Zsh or Fish shell, you can install Symfony's completion script to get auto completion when typing commands in the terminal. All commands support name and option completion, and some can even complete values.

*The terminal completes the command name "secrets:remove" and the argument "SOME_OTHER_SECRET".*

First, you have to install the completion script once. Run `bin/console completion --help` for the installation instructions for your shell.

When using Bash, make sure you installed and setup the "bash completion" package for your OS (typically named `bash-completion`).

After installing and restarting your terminal, you're all set to use completion (by default, by pressing the Tab key).

Many PHP tools are built using the Symfony Console component (e.g. Composer, PHPstan and Behat). If they are using version 5.4 or higher, you can also install their completion script to enable console completion:

```bash
php vendor/bin/phpstan completion --help
composer completion --help
```

If you are using the Symfony CLI tool, follow [these instructions](link-to-instructions) to enable autocompletion.

## Creating a Command

Commands are defined in classes and auto-registered using the `#[AsCommand]` attribute. For example, you may want a command to create a user:

```php
// src/Command/CreateUserCommand.php
namespace App\Command;

use Symfony\Component\Console\Attribute\AsCommand;
use Symfony\Component\Console\Command\Command;

// the name of the command is what users type after "php bin/console"
#[AsCommand(name: 'app:create-user')]
class CreateUserCommand
{
    public function __invoke(): int
    {
        // ... put here the code to create the user

        // this method must return an integer number with the "exit status code"
        // of the command. You can also use these constants to make code more readable

        // return this if there was no problem running the command
        // (it's equivalent to returning int(0))
        return Command::SUCCESS;

        // or return this if some error happened during the execution
        // (it's equivalent to returning int(1))
        // return Command::FAILURE;

        // or return this to indicate incorrect command usage; e.g. invalid options
        // or missing arguments (it's equivalent to returning int(2))
        // return Command::INVALID
    }
}
```

> **7.3** - Support for invokable commands that don't extend the base Command class was introduced in Symfony 7.3

If you can't use PHP attributes, register the command as a service and tag it with the `console.command` tag. If you're using the default `services.yaml` configuration, this is already done for you, thanks to autoconfiguration.

You can also use `#[AsCommand]` to add a description, usage exampless, and longer help text for the command:

```php
#[AsCommand(
    name: 'app:create-user',
    // this short description is shown when running "php bin/console list"
    description: 'Creates a new user.',
    // this is shown when running the command with the "--help" option
    help: 'This command allows you to create a user...',
    // this allows you to show one or more usage examples (no need to add the command name)
    usages: ['bob', 'alice --as-admin'],
)]
class CreateUserCommand
{
    public function __invoke(): int
    {
        // ...
    }
}
```

> **7.4** - The feature to define usage examples in the `#[AsCommand]` attribute was introduced in Symfony 7.4.

Additionally, you can extend the `Command` class to leverage advanced features like lifecycle hooks (e.g. `initialize()` and and `interact()`):

```php
use Symfony\Component\Console\Attribute\AsCommand;
use Symfony\Component\Console\Command\Command;
use Symfony\Component\Console\Input\InputInterface;
use Symfony\Component\Console\Output\OutputInterface;

#[AsCommand(name: 'app:create-user')]
class CreateUserCommand extends Command
{
    public function initialize(InputInterface $input, OutputInterface $output): void
    {
        // ...
    }

    public function interact(InputInterface $input, OutputInterface $output): void
    {
        // ...
    }

    public function __invoke(): int
    {
        // ...
    }
}
```

### Running the Command

After configuring and registering the command, you can run it in the terminal:

```bash
php bin/console app:create-user
```

As you might expect, this command will do nothing as you didn't write any logic yet. Add your own logic inside the `__invoke()` method.

### Command Aliases

You can define alternative names (aliases) for a command directly in its name using a pipe (`|`) separator. The first name in the list becomes the actual command name; the others are aliases that can also be used to run the command:

```php
// src/Command/CreateUserCommand.php
namespace App\Command;

use Symfony\Component\Console\Attribute\AsCommand;
use Symfony\Component\Console\Command\Command;

#[AsCommand(
    name: 'app:create-user|app:add-user|app:new-user',
    description: 'Creates a new user.',
)]
class CreateUserCommand extends Command
{
    // ...
}
```

> **7.4** - The ability to define aliases through the command name was introduced in Symfony 7.4.

## Console Output

The `__invoke()` method has access to the output stream to write messages to the console:

```php
// ...
public function __invoke(OutputInterface $output): int
{
    // outputs multiple lines to the console (adding "\n" at the end of each line)
    $output->writeln([
        'User Creator',
        '============',
        '',
    ]);

    // the value returned by someMethod() can be an iterator (https://php.net/iterator)
    // that generates and returns the messages with the 'yield' PHP keyword
    $output->writeln($this->someMethod());

    // outputs a message followed by a "\n"
    $output->writeln('Whoa!');

    // outputs a message without adding a "\n" at the end of the line
    $output->write('You are about to ');
    $output->write('create a user.');

    return Command::SUCCESS;
}
```

Now, try executing the command:

```bash
php bin/console app:create-user
```

**Output:**
```
User Creator
============

Whoa!
You are about to create a user.
```

### Output Sections

The regular console output can be divided into multiple independent regions called "output sections". Create one or more of these sections when you need to clear and overwrite the output information.

Sections are created with the `ConsoleOutput::section()` method, which returns an instance of `ConsoleSectionOutput`:

```php
// ...
use Symfony\Component\Console\Output\ConsoleOutputInterface;

#[AsCommand(name: 'app:my-command')]
class MyCommand
{
    public function __invoke(OutputInterface $output): int
    {
        if (!$output instanceof ConsoleOutputInterface) {
            throw new \LogicException('This command accepts only an instance of "ConsoleOutputInterface".');
        }

        $section1 = $output->section();
        $section2 = $output->section();

        $section1->writeln('Hello');
        $section2->writeln('World!');
        sleep(1);
        // Output displays "Hello\nWorld!\n"

        // overwrite() replaces all the existing section contents with the given content
        $section1->overwrite('Goodbye');
        sleep(1);
        // Output now displays "Goodbye\nWorld!\n"

        // clear() deletes all the section contents...
        $section2->clear();
        sleep(1);
        // Output now displays "Goodbye\n"

        // ...but you can also delete a given number of lines
        // (this example deletes the last two lines of the section)
        $section1->clear(2);
        sleep(1);
        // Output is now completely empty!

        // setting the max height of a section will make new lines replace the old ones
        $section1->setMaxHeight(2);
        $section1->writeln('Line1');
        $section1->writeln('Line2');
        $section1->writeln('Line3');

        return Command::SUCCESS;
    }
}
```

A new line is appended automatically when displaying information in a section.

Output sections let you manipulate the Console output in advanced ways, such as displaying multiple progress bars which are updated independently and appending rows to tables that have already been rendered.

> **Note:** Terminals only allow overwriting the visible content, so you must take into account the console height when trying to write/overwrite section contents.

## Console Input

Use input options or arguments to pass information to the command:

```php
use Symfony\Component\Console\Attribute\Argument;

// The #[Argument] attribute configures $username as a
// required input argument and its value is automatically
// passed to this parameter
public function __invoke(#[Argument('The username of the user.')] string $username, OutputInterface $output): int
{
    $output->writeln([
        'User Creator',
        '============',
        '',
    ]);

    $output->writeln('Username: '.$username);

    return Command::SUCCESS;
}
```

Now, you can pass the username to the command:

```bash
php bin/console app:create-user Wouter
```

**Output:**
```
User Creator
============

Username: Wouter
```

Read [Console Input (Arguments & Options)](link-to-doc) for more information about console options and arguments.

## Getting Services from the Service Container

To actually create a new user, the command has to access some services. Since your command is already registered as a service, you can use normal dependency injection. Imagine you have a `App\Service\UserManager` service that you want to access:

```php
// ...
use App\Service\UserManager;
use Symfony\Component\Console\Attribute\Argument;
use Symfony\Component\Console\Attribute\AsCommand;

#[AsCommand(name: 'app:create-user')]
class CreateUserCommand
{
    public function __construct(
        private UserManager $userManager
    ) {
    }

    public function __invoke(#[Argument] string $username, OutputInterface $output): int
    {
        // ...

        $this->userManager->create($username);

        $output->writeln('User successfully generated!');

        return Command::SUCCESS;
    }
}
```

## Command Lifecycle

Commands have three lifecycle methods that are invoked when running the command:

1.  **`initialize()` (optional)**
    This method is executed before the `interact()` and the `execute()` methods. Its main purpose is to initialize variables used in the rest of the command methods.
2.  **`interact()` (optional)**
    This method is executed after `initialize()` and before `execute()`. Its purpose is to check if some of the options/arguments are missing and interactively ask the user for those values. This is the last place where you can ask for missing required options/arguments. This method is called before validating the input. Note that it will not be called when the command is run without interaction (e.g. when passing the `--no-interaction` global option flag).
3.  **`__invoke()` (or `execute()`) (required)**
    This method is executed after `interact()` and `initialize()`. It contains the logic you want the command to execute and it must return an integer which will be used as the command exit status.

## Testing Commands

Symfony provides several tools to help you test your commands. The most useful one is the `CommandTester` class. It uses special input and output classes to ease testing without a real console:

```php
// tests/Command/CreateUserCommandTest.php
namespace App\Tests\Command;

use Symfony\Bundle\FrameworkBundle\Console\Application;
use Symfony\Bundle\FrameworkBundle\Test\KernelTestCase;
use Symfony\Component\Console\Tester\CommandTester;

class CreateUserCommandTest extends KernelTestCase
{
    public function testExecute(): void
    {
        self::bootKernel();
        $application = new Application(self::$kernel);

        $command = $application->find('app:create-user');
        $commandTester = new CommandTester($command);
        $commandTester->execute([
            // pass arguments to the helper
            'username' => 'Wouter',

            // prefix the key with two dashes when passing options,
            // e.g: '--some-option' => 'option_value',
            // use brackets for testing array value,
            // e.g: '--some-option' => ['option_value'],
        ]);

        $commandTester->assertCommandIsSuccessful();

        // the output of the command in the console
        $output = $commandTester->getDisplay();
        $this->assertStringContainsString('Username: Wouter', $output);

        // ...
    }
}
```

> **Note:** If you are using a single-command application, call `setAutoExit(false)` on it to get the command result in `CommandTester`.

You can also test a whole console application by using `ApplicationTester`.

> **Note:** When testing commands using the `CommandTester` class, console events are not dispatched. If you need to test those events, use the `ApplicationTester` instead.

When testing commands using the `ApplicationTester` class, don't forget to disable the auto exit flag:

```php
$application = new Application();
$application->setAutoExit(false);

$tester = new ApplicationTester($application);
```

When testing `InputOption::VALUE_NONE` command options, you must pass `true` to them:

```php
$commandTester = new CommandTester($command);
$commandTester->execute(['--some-option' => true]);
```

> **Note:** When using the Console component in a standalone project, use `Application` and extend the normal `\PHPUnit\Framework\TestCase`.

When testing your commands, it could be useful to understand how your command reacts on different settings like the width and the height of the terminal, or even the color mode being used. You have access to such information thanks to the `Terminal` class:

```php
use Symfony\Component\Console\Terminal;

$terminal = new Terminal();

// gets the number of lines available
$height = $terminal->getHeight();

// gets the number of columns available
$width = $terminal->getWidth();

// gets the color mode
$colorMode = $terminal->getColorMode();

// changes the color mode
$colorMode = $terminal->setColorMode(AnsiColorMode::Ansi24);
```

## Logging Command Errors

Whenever an exception is thrown while running commands, Symfony adds a log message for it including the entire failing command. In addition, Symfony registers an event subscriber to listen to the `ConsoleEvents::TERMINATE` event and adds a log message whenever a command doesn't finish with the `0` exit status.

## Using Events And Handling Signals

When a command is running, many events are dispatched, one of them allows you to react to signals, read more in [this section](link-to-section).

## Profiling Commands

Symfony allows you to profile the execution of any command, including yours. First, make sure that the debug mode and the profiler are enabled. Then, add the `--profile` option when running the command:

```bash
php bin/console --profile app:my-command
```

Symfony will now collect data about the command execution, which is helpful to debug errors or check other issues. When the command execution is over, the profile is accessible through the web page of the profiler.

If you run the command in verbose mode (adding the `-v` option), Symfony will display in the output a clickable link to the command profile (if your terminal supports links). If you run it in debug verbosity (`-vvv`) you'll also see the time and memory consumed by the command.

> **7.4** - The collection of `dump()` calls by the profiler when using the `--profile` option was introduced in Symfony 7.4. Without this option, dumps are displayed directly in the console output.

> **Note:** When profiling the `messenger:consume` command from the Messenger component, add the `--no-reset` option to the command or you won't get any profile. Moreover, consider using the `--limit` option to only process a few messages to make the profile more readable in the profiler.

## Learn More

*   [How to Call Other Commands](link-to-doc)
*   [How to Color and Style the Console Output](link-to-doc)
*   [How to Call a Command from a Controller](link-to-doc)
*   [How to Define Commands as Services](link-to-doc)
*   [How to Hide Console Commands](link-to-doc)
*   [Console Input (Arguments & Options)](link-to-doc)
*   [How to Make Commands Lazily Loaded](link-to-doc)
*   [Prevent Running the Same Console Command Multiple Times](link-to-doc)
*   [How to Style a Console Command](link-to-doc)
*   [Verbosity Levels](link-to-doc)

The console component also contains a set of "helpers" - different small tools capable of helping you with different tasks:

*   **Question Helper:** interactively ask the user for information
*   **Formatter Helper:** customize the output colorization
*   **Progress Bar:** shows a progress bar
*   **Progress Indicator:** shows a progress indicator
*   **Table Helper:** displays tabular data as a table
*   **Debug Formatter Helper:** provides functions to output debug information when running an external program
*   **Process Helper:** allows you to run processes using DebugFormatterHelper
*   **Cursor Helper:** allows you to manipulate the cursor in the terminal
*   **Tree Helper:** displays tree-like structures

---

*This work, including the code samples, is licensed under a Creative Commons BY-SA 3.0 license.*
