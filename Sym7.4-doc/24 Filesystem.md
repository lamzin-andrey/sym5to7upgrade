# The Filesystem Component

**Edit this page**

The Filesystem component provides platform-independent utilities for filesystem operations and for file/directory paths manipulation.

## Installation

```bash
composer require symfony/filesystem
```

If you install this component outside of a Symfony application, you must require the `vendor/autoload.php` file in your code to enable the class autoloading mechanism provided by Composer. Read this article for more details.

## Usage

The component contains two main classes called `Filesystem` and `Path`:

```php
use Symfony\Component\Filesystem\Exception\IOExceptionInterface;
use Symfony\Component\Filesystem\Filesystem;
use Symfony\Component\Filesystem\Path;

$filesystem = new Filesystem();

try {
    $filesystem->mkdir(
        Path::normalize(sys_get_temp_dir().'/'.random_int(0, 1000)),
    );
} catch (IOExceptionInterface $exception) {
    echo "An error occurred while creating your directory at ".$exception->getPath();
}
```

## Filesystem Utilities

### `mkdir`

`mkdir()` creates a directory recursively. On POSIX filesystems, directories are created with a default mode value `0777`. You can use the second argument to set your own mode:

```php
$filesystem->mkdir('/tmp/photos', 0700);
```

You can pass an array or any `Traversable` object as the first argument.

This function ignores already existing directories.

The directory permissions are affected by the current `umask`. Set the `umask` for your webserver, use PHP's `umask` function or use the `chmod` function after the directory has been created.

### `exists`

`exists()` checks for the presence of one or more files or directories and returns `false` if any of them is missing:

```php
// if this absolute directory exists, returns true
$filesystem->exists('/tmp/photos');

// if rabbit.jpg exists and bottle.png does not exist, returns false
// non-absolute paths are relative to the directory where the running PHP script is stored
$filesystem->exists(['rabbit.jpg', 'bottle.png']);
```

You can pass an array or any `Traversable` object as the first argument.

### `copy`

`copy()` makes a copy of a single file (use `mirror()` to copy directories). If the target already exists, the file is copied only if the source modification date is later than the target. This behavior can be overridden by the third boolean argument:

```php
// works only if image-ICC has been modified after image.jpg
$filesystem->copy('image-ICC.jpg', 'image.jpg');

// image.jpg will be overridden
$filesystem->copy('image-ICC.jpg', 'image.jpg', true);
```

### `touch`

`touch()` sets access and modification time for a file. The current time is used by default. You can set your own with the second argument. The third argument is the access time:

```php
// sets modification time to the current timestamp
$filesystem->touch('file.txt');
// sets modification time 10 seconds in the future
$filesystem->touch('file.txt', time() + 10);
// sets access time 10 seconds in the past
$filesystem->touch('file.txt', time(), time() - 10);
```

You can pass an array or any `Traversable` object as the first argument.

### `chown`

`chown()` changes the owner of a file. The third argument is a boolean recursive option:

```php
// sets the owner of the lolcat video to www-data
$filesystem->chown('lolcat.mp4', 'www-data');
// changes the owner of the video directory recursively
$filesystem->chown('/video', 'www-data', true);
```

You can pass an array or any `Traversable` object as the first argument.

### `chgrp`

`chgrp()` changes the group of a file. The third argument is a boolean recursive option:

```php
// sets the group of the lolcat video to nginx
$filesystem->chgrp('lolcat.mp4', 'nginx');
// changes the group of the video directory recursively
$filesystem->chgrp('/video', 'nginx', true);
```

You can pass an array or any `Traversable` object as the first argument.

### `chmod`

`chmod()` changes the mode or permissions of a file. The fourth argument is a boolean recursive option:

```php
// sets the mode of the video to 0600
$filesystem->chmod('video.ogg', 0600);
// changes the mode of the src directory recursively
$filesystem->chmod('src', 0700, 0000, true);
```

You can pass an array or any `Traversable` object as the first argument.

### `remove`

`remove()` deletes files, directories and symlinks:

```php
$filesystem->remove(['symlink', '/path/to/directory', 'activity.log']);
```

You can pass an array or any `Traversable` object as the first argument.

### `rename`

`rename()` changes the name of a single file or directory:

```php
// renames a file
$filesystem->rename('/tmp/processed_video.ogg', '/path/to/store/video_647.ogg');
// renames a directory
$filesystem->rename('/tmp/files', '/path/to/store/files');
// if the target already exists, a third boolean argument is available to overwrite.
$filesystem->rename('/tmp/processed_video2.ogg', '/path/to/store/video_647.ogg', true);
```

### `symlink`

`symlink()` creates a symbolic link from the target to the destination. If the filesystem does not support symbolic links, a third boolean argument is available:

```php
// creates a symbolic link
$filesystem->symlink('/path/to/source', '/path/to/destination');
// duplicates the source directory if the filesystem
// does not support symbolic links
$filesystem->symlink('/path/to/source', '/path/to/destination', true);
```

### `readlink`

`readlink()` read links targets.

The `readlink()` method provided by the Filesystem component behaves in the same way on all operating systems (unlike PHP's `readlink` function):

```php
// returns the next direct target of the link without considering the existence of the target
$filesystem->readlink('/path/to/link');

// returns its absolute fully resolved final version of the target (if there are nested links, they are resolved)
$filesystem->readlink('/path/to/link', true);
```

Its behavior is the following:

*   When `$canonicalize` is `false`:
    *   if `$path` does not exist or is not a link, it returns `null`.
    *   if `$path` is a link, it returns the next direct target of the link without considering the existence of the target.
*   When `$canonicalize` is `true`:
    *   if `$path` does not exist, it returns `null`.
    *   if `$path` exists, it returns its absolute fully resolved final version.

If you wish to canonicalize the path without checking its existence, you can use `canonicalize()` method instead.

### `makePathRelative`

`makePathRelative()` takes two absolute paths and returns the relative path from the second path to the first one:

```php
// returns '../'
$filesystem->makePathRelative(
    '/var/lib/symfony/src/Symfony/',
    '/var/lib/symfony/src/Symfony/Component'
);
// returns 'videos/'
$filesystem->makePathRelative('/tmp/videos', '/tmp');
```

### `mirror`

`mirror()` copies all the contents of the source directory into the target one (use the `copy()` method to copy single files):

```php
$filesystem->mirror('/path/to/source', '/path/to/target');
```

### `isAbsolutePath`

`isAbsolutePath()` returns `true` if the given path is absolute, `false` otherwise:

```php
// returns true
$filesystem->isAbsolutePath('/tmp');
// returns true
$filesystem->isAbsolutePath('c:\\Windows');
// returns false
$filesystem->isAbsolutePath('tmp');
// returns false
$filesystem->isAbsolutePath('../dir');
```

### `tempnam`

`tempnam()` creates a temporary file with a unique filename, and returns its path, or throw an exception on failure:

```php
// returns a path like : /tmp/prefix_wyjgtF
$filesystem->tempnam('/tmp', 'prefix_');
// returns a path like : /tmp/prefix_wyjgtF.png
$filesystem->tempnam('/tmp', 'prefix_', '.png');
```

### `dumpFile`

`dumpFile()` saves the given contents into a file (creating the file and its directory if they don't exist). It does this in an atomic manner: it writes a temporary file first and then moves it to the new file location when it's finished. This means that the user will always see either the complete old file or complete new file (but never a partially-written file):

```php
$filesystem->dumpFile('file.txt', 'Hello World');
```

The `file.txt` file contains `Hello World` now.

### `appendToFile`

`appendToFile()` adds new contents at the end of some file:

```php
$filesystem->appendToFile('logs.txt', 'Email sent to user@example.com');
// the third argument tells whether the file should be locked when writing to it
$filesystem->appendToFile('logs.txt', 'Email sent to user@example.com', true);
```

If either the file or its containing directory doesn't exist, this method creates them before appending the contents.

### `readFile`

> **7.1** The `readFile()` method was introduced in Symfony 7.1.

`readFile()` returns all the contents of a file as a string. Unlike the `file_get_contents` function from PHP, it throws an exception when the given file path is not readable and when passing the path to a directory instead of a file:

```php
$contents = $filesystem->readFile('/some/path/to/file.txt');
```

The `$contents` variable now stores all the contents of the `file.txt` file.

## Path Manipulation Utilities

Dealing with file paths usually involves some difficulties:

*   **Platform differences**: file paths look different on different platforms. UNIX file paths start with a slash (`"/"`), while Windows file paths start with a system drive (`"C:"`). UNIX uses forward slashes, while Windows uses backslashes by default. However, Windows also accepts forward slashes, so both types of separators generally work.
*   **Absolute/relative paths**: web applications frequently need to deal with absolute and relative paths. Converting one to the other properly is tricky and repetitive.

`Path` provides utility methods to tackle those issues.

### Canonicalization

Returns the shortest path name equivalent to the given path. It applies the following rules iteratively until no further processing can be done:

1.  `"."` segments are removed;
2.  `".."` segments are resolved;
3.  backslashes (`"\"`) are converted into forward slashes (`"/"`);
4.  root paths (`"/"` and `"C:/"`) always terminate with a slash;
5.  non-root paths never terminate with a slash;
6.  schemes (such as `"phar://"`) are kept;
7.  replace `~` with the user's home directory.

You can canonicalize a path with `canonicalize()`:

```php
echo Path::canonicalize('/var/www/vhost/webmozart/../config.ini');
// => /var/www/vhost/config.ini
```

You can pass absolute paths and relative paths to the `canonicalize()` method. When a relative path is passed, `".."` segments at the beginning of the path are kept:

```php
echo Path::canonicalize('../uploads/../config/config.yaml');
// => ../config/config.yaml
```

Malformed paths are returned unchanged:

```php
echo Path::canonicalize('C:Programs/PHP/php.ini');
// => C:Programs/PHP/php.ini
```

### Joining Paths

The `join()` method concatenates the given paths and normalizes separators. It's a cleaner alternative to string concatenation for building file paths:

```php
echo Path::join('/var/www', 'vhost', 'config.ini');
// => /var/www/vhost/config.ini

echo Path::join('C:\\Program Files', 'PHP', 'php.ini');
// => C:/Program Files/PHP/php.ini
// (both forward slashes and backslashes work on Windows)
```

The `join()` method handles multiple scenarios correctly:

Empty parts are ignored:

```php
echo Path::join('/var/www', '', 'config.ini');
// => /var/www/config.ini
```

Leading slashes in subsequent arguments are removed:

```php
echo Path::join('/var/www', '/etc', 'config.ini');
// => /var/www/etc/config.ini
```

Trailing slashes are preserved only for root paths:

```php
echo Path::join('/var/www', 'vhost/');
// => /var/www/vhost

echo Path::join('/', '');
// => /
```

Works with any number of arguments:

```php
echo Path::join('/var', 'www', 'vhost', 'symfony', 'config', 'config.ini');
// => /var/www/vhost/symfony/config/config.ini
```

### Converting Absolute/Relative Paths

Absolute/relative paths can be converted with the methods `makeAbsolute()` and `makeRelative()`.

`makeAbsolute()` method expects a relative path and a base path to base that relative path upon:

```php
echo Path::makeAbsolute('config/config.yaml', '/var/www/project');
// => /var/www/project/config/config.yaml
```

If an absolute path is passed in the first argument, the absolute path is returned unchanged:

```php
echo Path::makeAbsolute('/usr/share/lib/config.ini', '/var/www/project');
// => /usr/share/lib/config.ini
```

The method resolves `".."` segments, if there are any:

```php
echo Path::makeAbsolute('../config/config.yaml', '/var/www/project/uploads');
// => /var/www/project/config/config.yaml
```

This method is very useful if you want to be able to accept relative paths (for example, relative to the root directory of your project) and absolute paths at the same time.

`makeRelative()` is the inverse operation to `makeAbsolute()`:

```php
echo Path::makeRelative('/var/www/project/config/config.yaml', '/var/www/project');
// => config/config.yaml
```

If the path is not within the base path, the method will prepend `".."` segments as necessary:

```php
echo Path::makeRelative('/var/www/project/config/config.yaml', '/var/www/project/uploads');
// => ../config/config.yaml
```

Use `isAbsolute()` and `isRelative()` to check whether a path is absolute or relative:

```php
Path::isAbsolute('C:\Programs\PHP\php.ini')
// => true
```

All four methods internally canonicalize the passed path.

### Finding Longest Common Base Paths

When you store absolute file paths on the file system, this leads to a lot of duplicated information:

```php
return [
    '/var/www/vhosts/project/httpdocs/config/config.yaml',
    '/var/www/vhosts/project/httpdocs/config/routing.yaml',
    '/var/www/vhosts/project/httpdocs/config/services.yaml',
    '/var/www/vhosts/project/httpdocs/images/banana.gif',
    '/var/www/vhosts/project/httpdocs/uploads/images/nicer-banana.gif',
];
```

Especially when storing many paths, the amount of duplicated information is noticeable. You can use `getLongestCommonBasePath()` to check a list of paths for a common base path:

```php
$basePath = Path::getLongestCommonBasePath(
    '/var/www/vhosts/project/httpdocs/config/config.yaml',
    '/var/www/vhosts/project/httpdocs/config/routing.yaml',
    '/var/www/vhosts/project/httpdocs/config/services.yaml',
    '/var/www/vhosts/project/httpdocs/images/banana.gif',
    '/var/www/vhosts/project/httpdocs/uploads/images/nicer-banana.gif'
);
// => /var/www/vhosts/project/httpdocs
```

Use this common base path to shorten the stored paths:

```php
return [
    $basePath.'/config/config.yaml',
    $basePath.'/config/routing.yaml',
    $basePath.'/config/services.yaml',
    $basePath.'/images/banana.gif',
    $basePath.'/uploads/images/nicer-banana.gif',
];
```

`getLongestCommonBasePath()` always returns canonical paths.

Use `isBasePath()` to test whether a path is a base path of another path:

```php
Path::isBasePath("/var/www", "/var/www/project");
// => true

Path::isBasePath("/var/www", "/var/www/project/..");
// => true

Path::isBasePath("/var/www", "/var/www/project/../..");
// => false
```

### Finding Directories/Root Directories

PHP offers the function `dirname` to obtain the directory path of a file path. This method has a few quirks:

1.  `dirname()` does not accept backslashes on UNIX
2.  `dirname("C:/Programs")` returns `"C:"`, not `"C:/"`
3.  `dirname("C:/")` returns `"."`, not `"C:/"`
4.  `dirname("C:")` returns `"."`, not `"C:/"`
5.  `dirname("Programs")` returns `"."`, not `""`
6.  `dirname()` does not canonicalize the result

`getDirectory()` fixes these shortcomings:

```php
echo Path::getDirectory("C:\Programs");
// => C:/
```

Additionally, you can use `getRoot()` to obtain the root of a path:

```php
echo Path::getRoot("/etc/apache2/sites-available");
// => /

echo Path::getRoot("C:\Programs\Apache\Config");
// => C:/
```

## Error Handling

Whenever something wrong happens, an exception implementing `ExceptionInterface` or `IOExceptionInterface` is thrown.
