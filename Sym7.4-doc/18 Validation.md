# Validation

**Edit this page**

Validation is a very common task in web applications. Data entered in forms needs to be validated. Data also needs to be validated before it is written into a database or passed to a web service.

Symfony provides a Validator component to handle this for you. This component is based on the JSR303 Bean Validation specification.

## Installation

In applications using Symfony Flex, run this command to install the validator before using it:

```bash
composer require symfony/validator
```

If your application doesn't use Symfony Flex, you might need to do some manual configuration to enable validation. Check out the Validation configuration reference.

## The Basics of Validation

The best way to understand validation is to see it in action. To start, suppose you've created a plain-old-PHP object that you need to use somewhere in your application:

```php
// src/Entity/Author.php
namespace App\Entity;

class Author
{
    private string $name;
}
```

So far, this is an ordinary class that serves some purpose inside your application. The goal of validation is to tell you if the data of an object is valid. For this to work, you'll configure a list of rules (called constraints) that the object must follow in order to be valid. These rules are usually defined using PHP code or attributes but they can also be defined as `.yaml` or `.xml` files inside the `config/validator/` directory.

For example, to indicate that the `$name` property must not be empty, add the following:

```php
// src/Entity/Author.php
namespace App\Entity;

// ...
use Symfony\Component\Validator\Constraints as Assert;

class Author
{
    #[Assert\NotBlank]
    private string $name;
}
```

Adding this configuration by itself does not yet guarantee that the value will not be blank; you can still set it to a blank value if you want. To actually guarantee that the value adheres to the constraint, the object must be passed to the validator service to be checked.

Symfony's validator uses PHP reflection, as well as "getter" methods, to get the value of any property, so they can be public, private or protected (see Validation).

Symfony provides a JSON schema for validation mapping files that enables autocompletion and validation in IDEs like PhpStorm. Add the following `$schema` key at the beginning of your YAML files to enable this feature:

```yaml
# config/validator/validation.yaml
'$schema': https://symfony.com/schema/dic/constraint-mapping/constraint-mapping-1.0.json
App\Entity\Author:
    properties:
        # your IDE will now provide autocompletion here...
```

> **7.4** - The JSON schema for validation mapping files was introduced in Symfony 7.4.

### Using the Validator Service

Next, to actually validate an `Author` object, use the `validate()` method on the validator service (which implements `ValidatorInterface`). The job of the validator is to read the constraints (i.e. rules) of a class and verify if the data on the object satisfies those constraints. If validation fails, a non-empty list of errors (`ConstraintViolationList` class) is returned. Take this simple example from inside a controller:

```php
// ...
use App\Entity\Author;
use Symfony\Component\HttpFoundation\Response;
use Symfony\Component\Validator\Validator\ValidatorInterface;

// ...
public function author(ValidatorInterface $validator): Response
{
    $author = new Author();

    // ... do something to the $author object

    $errors = $validator->validate($author);

    if (count($errors) > 0) {
        /*
         * Uses a __toString method on the $errors variable which is a
         * ConstraintViolationList object. This gives us a nice string
         * for debugging.
         */
        $errorsString = (string) $errors;

        return new Response($errorsString);
    }

    return new Response('The author is valid! Yes!');
}
```

If the `$name` property is empty, you will see the following error message:

```
Object(App\Entity\Author).name:
    This value should not be blank.
```

If you insert a value into the name property, the happy success message will appear.

Most of the time, you won't interact directly with the validator service or need to worry about printing out the errors. Most of the time, you'll use validation indirectly when handling submitted form data. For more information, see how to validate Symfony forms.

You could also pass the collection of errors into a template:

```php
if (count($errors) > 0) {
    return $this->render('author/validation.html.twig', [
        'errors' => $errors,
    ]);
}
```

Inside the template, you can output the list of errors exactly as needed:

```twig
{# templates/author/validation.html.twig #}
<h3>The author has the following errors</h3>
<ul>
{% for error in errors %}
    <li>{{ error.message }}</li>
{% endfor %}
</ul>
```

Each validation error (called a "constraint violation"), is represented by a `ConstraintViolation` object. This object allows you, among other things, to get the constraint that caused this violation thanks to the `ConstraintViolation::getConstraint()` method.

### Validation Callables

The Validation also allows you to create a closure to validate values against a set of constraints (useful for example when validating Console command answers or when validating OptionsResolver values):

*   `createCallable()` - This returns a closure that throws `ValidationFailedException` when the constraints aren't matched.
*   `createIsValidCallable()` - This returns a closure that returns `false` when the constraints aren't matched.

## Constraints

The validator is designed to validate objects against constraints (i.e. rules). In order to validate an object, simply map one or more constraints to its class and then pass it to the validator service.

Internally, a constraint is a PHP object that makes an assertive statement. In real life, a constraint could be: 'The cake must not be burned'. In Symfony, constraints are similar: they are assertions that a condition is true. Given a value, a constraint will tell you if that value adheres to the rules of the constraint.

### Supported Constraints

Symfony packages many of the most commonly-needed constraints:

#### Basic Constraints

These are the basic constraints: use them to assert very basic things about the value of properties or the return value of methods on your object.

*   Blank
*   IsFalse
*   IsNull
*   IsTrue
*   NotBlank
*   NotNull
*   Type

#### String Constraints

*   Charset
*   Cidr
*   CssColor
*   Email
*   ExpressionSyntax
*   Hostname
*   Ip
*   Json
*   Length
*   MacAddress
*   NoSuspiciousCharacters
*   NotCompromisedPassword
*   PasswordStrength
*   Regex
*   Twig
*   Ulid
*   Url
*   UserPassword
*   Uuid
*   WordCount
*   Yaml

#### Comparison Constraints

*   DivisibleBy
*   EqualTo
*   GreaterThan
*   GreaterThanOrEqual
*   IdenticalTo
*   LessThan
*   LessThanOrEqual
*   NotEqualTo
*   NotIdenticalTo
*   Range
*   Unique

#### Number Constraints

*   Negative
*   NegativeOrZero
*   Positive
*   PositiveOrZero

#### Date Constraints

*   Date
*   DateTime
*   Time
*   Timezone
*   Week

#### Choice Constraints

*   Choice
*   Country
*   Language
*   Locale

#### File Constraints

*   File
*   Image
*   Video

#### Financial and other Number Constraints

*   Bic
*   CardScheme
*   Currency
*   Iban
*   Isbn
*   Isin
*   Issn
*   Luhn

#### Doctrine Constraints

*   DisableAutoMapping
*   EnableAutoMapping
*   UniqueEntity

#### Other Constraints

*   All
*   AtLeastOneOf
*   Callback
*   Cascade
*   Collection
*   Compound
*   Count
*   Expression
*   GroupSequence
*   Sequentially
*   Traverse
*   Valid
*   When

You can also create your own custom constraints. This topic is covered in the *How to Create a Custom Validation Constraint* article.

### Constraint Configuration

Some constraints, like `NotBlank`, are simple whereas others, like the `Choice` constraint, have several configuration options available. Suppose that the `Author` class has another property called `genre` that defines the literature genre mostly associated with the author, which can be set to either "fiction" or "non-fiction":

```php
// src/Entity/Author.php
namespace App\Entity;

// ...
use Symfony\Component\Validator\Constraints as Assert;

class Author
{
    #[Assert\Choice(
        choices: ['fiction', 'non-fiction'],
        message: 'Choose a valid genre.',
    )]
    private string $genre;

    // ...
}
```

### Constraints in Form Classes

Constraints can be defined while building the form via the `constraints` option of the form fields:

```php
use Symfony\Component\Validator\Constraints as Assert;

public function buildForm(FormBuilderInterface $builder, array $options): void
{
    $builder
        ->add('myField', TextType::class, [
            'required' => true,
            'constraints' => [new Assert\Length(min: 3)],
        ])
    ;
}
```

## Constraint Targets

Constraints can be applied to a class property (e.g. `name`), a getter method (e.g. `getFullName()`) or an entire class. Property constraints are the most common and easy to use. Getter constraints allow you to specify more complex validation rules. Finally, class constraints are intended for scenarios where you want to validate a class as a whole.

### Properties

Validating class properties is the most basic validation technique. Symfony allows you to validate private, protected or public properties. The next listing shows you how to configure the `$firstName` property of an `Author` class to have at least 3 characters.

```php
// src/Entity/Author.php

// ...
use Symfony\Component\Validator\Constraints as Assert;

class Author
{
    #[Assert\NotBlank]
    #[Assert\Length(min: 3)]
    private string $firstName;
}
```

> The validator will use a value `null` if a typed property is uninitialized. This can cause unexpected behavior if the property holds a value when initialized. In order to avoid this, make sure all properties are initialized before validating them.

### Getters

Constraints can also be applied to the return value of a method. Symfony allows you to add a constraint to any private, protected or public method whose name starts with "get", "is" or "has". In this guide, these types of methods are referred to as "getters".

The benefit of this technique is that it allows you to validate your object dynamically. For example, suppose you want to make sure that a password field doesn't match the first name of the user (for security reasons). You can do this by creating an `isPasswordSafe()` method, and then asserting that this method must return `true`:

```php
// src/Entity/Author.php
namespace App\Entity;

// ...
use Symfony\Component\Validator\Constraints as Assert;

class Author
{
    #[Assert\IsTrue(message: 'The password cannot match your first name')]
    public function isPasswordSafe(): bool
    {
        // ... return true or false
    }
}
```

Now, create the `isPasswordSafe()` method and include the logic you need:

```php
public function isPasswordSafe(): bool
{
    return $this->firstName !== $this->password;
}
```

The keen-eyed among you will have noticed that the prefix of the getter ("get", "is" or "has") is omitted in the mappings for the YAML, XML and PHP formats. This allows you to move the constraint to a property with the same name later (or vice versa) without changing your validation logic.

### Classes

Some constraints apply to the entire class being validated. For example, the `Callback` constraint is a generic constraint that's applied to the class itself. When that class is validated, methods specified by that constraint are simply executed so that each can provide more custom validation.

## Validating Object With Inheritance

When you validate an object that extends another class, the validator automatically validates constraints defined in the parent class as well.

The constraints defined in the parent properties will be applied to the child properties even if the child properties override those constraints. Symfony will always merge the parent constraints for each property.

You can't change this behavior, but you can overcome it by defining the parent and the child constraints in different validation groups and then select the appropriate group when validating each object.

## Extending Validation for a Class

Sometimes you may want to add or override validation constraints on a class you cannot modify (for example, a model coming from a third party library or a bundle).

Suppose you use a third party `Product` class that validates the `name` property with a minimum length of 2, but in your application you want to enforce a minimum of 10 characters.

To do this, create a separate class and use the `#[ExtendsValidationFor]` attribute to tell the Validator which class should receive these constraints. Your new class name is irrelevant and the class is typically made abstract to make it clear it is never instantiated:

```php
use Symfony\Component\Validator\Attribute\ExtendsValidationFor;
use Symfony\Component\Validator\Constraints as Assert;

#[ExtendsValidationFor(Product::class)]
abstract class MyProductValidation
{
    #[Assert\NotBlank(groups: ['my_app'])]
    #[Assert\Length(min: 10, groups: ['my_app'])]
    public string $name = '';
}
```

The constraints defined in this class are applied to the target class (`Product`) as if they were defined there.

> You can only define constraints for properties that exist on the target class. Otherwise, a `MappingException` is thrown.

> **7.4** - The `#[ExtendsValidationFor]` attribute was introduced in Symfony 7.4.

## Debugging the Constraints

Use the `debug:validator` command to list the validation constraints of a given class:

```bash
php bin/console debug:validator 'App\Entity\SomeClass'
```

```
App\Entity\SomeClass
-----------------------------------------------------

+---------------+--------------------------------------------------+---------+------------------------------------------------------------+
| Property      | Name                                             | Groups  | Options                                                    |
+---------------+--------------------------------------------------+---------+------------------------------------------------------------+
| firstArgument | Symfony\Component\Validator\Constraints\NotBlank | Default | [                                                          |
|               |                                                  |         |   "message" => "This value should not be blank.",          |
|               |                                                  |         |   "allowNull" => false,                                    |
|               |                                                  |         |   "normalizer" => null,                                    |
|               |                                                  |         |   "payload" => null                                        |
|               |                                                  |         | ]                                                          |
| firstArgument | Symfony\Component\Validator\Constraints\Email    | Default | [                                                          |
|               |                                                  |         |   "message" => "This value is not a valid email address.", |
|               |                                                  |         |   "mode" => null,                                          |
|               |                                                  |         |   "normalizer" => null,                                    |
|               |                                                  |         |   "payload" => null                                        |
|               |                                                  |         | ]                                                          |
+---------------+--------------------------------------------------+---------+------------------------------------------------------------+
```

You can also validate all the classes stored in a given directory:

```bash
php bin/console debug:validator src/Entity
```

## Final Thoughts

The Symfony validator is a powerful tool that can be leveraged to guarantee that the data of any object is "valid". The power behind validation lies in "constraints", which are rules that you can apply to properties or getter methods of your object. And while you'll most commonly use the validation framework indirectly when using forms, remember that it can be used anywhere to validate any object.
