
# Testing

Edit this page

Whenever you write a new line of code, you also potentially add new bugs. To build better and more reliable applications, you should test your code using both functional and unit tests.

Symfony integrates with an independent library called PHPUnit to give you a rich testing framework. This article covers the PHPUnit basics you'll need to write Symfony tests. To learn everything about PHPUnit and its features, read the official PHPUnit documentation.

## Types of Tests

There are many types of automated tests and precise definitions often differ from project to project. In Symfony, the following definitions are used. If you have learned something different, that is not necessarily wrong, merely different from what the Symfony documentation is using.

*   **Unit Tests**
    These tests ensure that individual units of source code (e.g. a single class) behave as intended.
*   **Integration Tests**
    These tests test a combination of classes and commonly interact with Symfony's service container. These tests do not yet cover the fully working application, those are called Application tests.
*   **Application Tests**
    Application tests (also known as functional tests) test the behavior of a complete application. They make HTTP requests (both real and simulated ones) and test that the response is as expected.

## Installation

Before creating your first test, install symfony/test-pack, which installs some other packages needed for testing (such as phpunit/phpunit):

```bash
composer require --dev symfony/test-pack
```

After the library is installed, try running PHPUnit:

```bash
php bin/phpunit
```

This command automatically runs your application tests. Each test is a PHP class ending with "Test" (e.g. BlogControllerTest) that lives in the `tests/` directory of your application.

PHPUnit is configured by the `phpunit.dist.xml` file in the root of your application (in PHPUnit versions older than 10, the file is named `phpunit.xml.dist`). The default configuration provided by Symfony Flex will be enough in most cases. Read the PHPUnit documentation to discover all possible configuration options (e.g. to enable code coverage or to split your test into multiple "test suites").

Symfony Flex automatically creates `phpunit.dist.xml` and `tests/bootstrap.php`. If these files are missing, you can try running the recipe again using `composer recipes:install phpunit/phpunit --force -v`.

## Unit Tests

A unit test ensures that individual units of source code (e.g. a single class or some specific method in some class) meet their design and behave as intended. Writing unit tests in a Symfony application is no different from writing standard PHPUnit unit tests. You can learn about it in the PHPUnit documentation: Writing Tests for PHPUnit.

By convention, the `tests/` directory should replicate the directory of your application for unit tests. So, if you're testing a class in the `src/Form/` directory, put the test in the `tests/Form/` directory. Autoloading is automatically enabled via the `vendor/autoload.php` file (as configured by default in the `phpunit.dist.xml` file).

You can run tests using the `bin/phpunit` command:

```bash
php bin/phpunit
php bin/phpunit tests/Form
php bin/phpunit tests/Form/UserTypeTest.php
```

In large test suites, it can make sense to create subdirectories for each type of test (`tests/Unit/`, `tests/Integration/`, `tests/Application/`, etc.).

## Integration Tests

An integration test will test a larger part of your application compared to a unit test (e.g. a combination of services). Integration tests might want to use the Symfony Kernel to fetch a service from the dependency injection container.

Symfony provides a `KernelTestCase` class to help you create and boot the kernel in your tests using `bootKernel()`:

```php
// tests/Service/NewsletterGeneratorTest.php
namespace App\Tests\Service;

use Symfony\Bundle\FrameworkBundle\Test\KernelTestCase;

class NewsletterGeneratorTest extends KernelTestCase
{
    public function testSomething(): void
    {
        self::bootKernel();

        // ...
    }
}
```

The `KernelTestCase` also makes sure your kernel is rebooted for each test. This assures that each test is run independently from each other.

To run your application tests, the `KernelTestCase` class needs to find the application kernel to initialize. The kernel class is usually defined in the `KERNEL_CLASS` environment variable (included in the default `.env.test` file provided by Symfony Flex):

```ini
# .env.test
KERNEL_CLASS=App\Kernel
```

If your use case is more complex, you can also override the `getKernelClass()` or `createKernel()` methods of your functional test, which takes precedence over the `KERNEL_CLASS` env var.

### Set-up your Test Environment

The tests create a kernel that runs in the `test` environment. This allows you to have special settings for your tests inside `config/packages/test/`.

If you have Symfony Flex installed, some packages already installed some useful test configuration. For example, by default, the Twig bundle is configured to be especially strict to catch errors before deploying your code to production:

```yaml
# config/packages/test/twig.yaml
twig:
    strict_variables: true
```

You can also use a different environment entirely, or override the default debug mode (`true`) by passing each as options to the `bootKernel()` method:

```php
self::bootKernel([
    'environment' => 'my_test_env',
    'debug'       => false,
]);
```

It is recommended to run your test with `debug` set to `false` on your CI server, as it significantly improves test performance. This disables clearing the cache. If your tests don't run in a clean environment each time, you have to manually clear it using for instance this code in `tests/bootstrap.php`:

```php
// ...

// ensure a fresh cache when debug mode is disabled
(new \Symfony\Component\Filesystem\Filesystem())->remove(__DIR__.'/../var/cache/test');
```

### Customizing Environment Variables

If you need to customize some environment variables for your tests (e.g. the `DATABASE_URL` used by Doctrine), you can do that by overriding anything you need in your `.env.test` file:

```ini
# .env.test

# ...
DATABASE_URL="mysql://db_user:db_password@127.0.0.1:3306/db_name_test?serverVersion=8.
```