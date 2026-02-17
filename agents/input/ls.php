<?php

class FileLister
{
    private array $excludedDirs = ['vendor/', 'var/', '.idea/', 'test/', 'public/', 'bin/'];
    private array $excludedExtensions = ['.dist', '.xml', '.lock', '.txt'];
    
    /**
     * Получает список файлов с сортировкой по приоритету
     */
    public function getSortedFileList(string $directory = '.'): array
    {
        $files = $this->scanDirectoryRecursive($directory);
        $this->applyFilters($files);
        $this->sortByPriority($files);
        
        return $files;
    }
    
    /**
     * Рекурсивно сканирует директорию и собирает информацию о файлах
     */
    private function scanDirectoryRecursive(string $directory): array
    {
        $files = [];
        $iterator = new RecursiveIteratorIterator(
            new RecursiveDirectoryIterator($directory, RecursiveDirectoryIterator::SKIP_DOTS),
            RecursiveIteratorIterator::SELF_FIRST
        );
        
        foreach ($iterator as $fileInfo) {
            $relativePath = $this->getRelativePath($fileInfo->getPathname(), $directory);
            
            // Пропускаем директории
            if ($fileInfo->isDir()) {
                continue;
            }
            
            // Получаем информацию о файле в формате ls -la
            $fileData = $this->getFileInfo($fileInfo, $relativePath);
            
            if ($fileData) {
                $files[] = $fileData;
            }
        }
        
        return $files;
    }
    
    /**
     * Получает относительный путь файла
     */
    private function getRelativePath(string $absolutePath, string $baseDirectory): string
    {
        $basePath = realpath($baseDirectory);
        $absolutePath = realpath($absolutePath);
        
        if (strpos($absolutePath, $basePath) === 0) {
            return ltrim(substr($absolutePath, strlen($basePath)), DIRECTORY_SEPARATOR);
        }
        
        return $absolutePath;
    }
    
    /**
     * Получает информацию о файле в формате ls -la
     */
    private function getFileInfo(SplFileInfo $fileInfo, string $relativePath): ?array
    {
        $perms = $fileInfo->getPerms();
        $stat = stat($fileInfo->getPathname());
        
        if ($stat === false) {
            return null;
        }
        
        $permissions = $this->formatPermissions($perms);
        $owner = function_exists('posix_getpwuid') ? posix_getpwuid($stat['uid'])['name'] ?? $stat['uid'] : $stat['uid'];
        $group = function_exists('posix_getgrgid') ? posix_getgrgid($stat['gid'])['name'] ?? $stat['gid'] : $stat['gid'];
        $size = $stat['size'];
        $modified = date('M d  Y', $stat['mtime']);
        
        return [
            'path' => $relativePath,
            'permissions' => $permissions,
            'links' => $stat['nlink'],
            'owner' => $owner,
            'group' => $group,
            'size' => $size,
            'modified' => $modified,
            'filename' => $fileInfo->getFilename(),
            'display_line' => sprintf(
                "%s %2d %-8s %-8s %8d %s %s",
                $permissions,
                $stat['nlink'],
                $owner,
                $group,
                $size,
                $modified,
                $relativePath
            )
        ];
    }
    
    /**
     * Форматирует права доступа в виде строки (как в ls -la)
     */
    private function formatPermissions(int $perms): string
    {
        $symbolic = '';
        
        // Тип файла
        $symbolic .= ($perms & 0x4000) ? 'd' : '-';
        $symbolic .= ($perms & 0x0100) ? 'r' : '-';
        $symbolic .= ($perms & 0x0080) ? 'w' : '-';
        $symbolic .= ($perms & 0x0040) ? (($perms & 0x0800) ? 's' : 'x') : (($perms & 0x0800) ? 'S' : '-');
        $symbolic .= ($perms & 0x0020) ? 'r' : '-';
        $symbolic .= ($perms & 0x0010) ? 'w' : '-';
        $symbolic .= ($perms & 0x0008) ? (($perms & 0x0400) ? 's' : 'x') : (($perms & 0x0400) ? 'S' : '-');
        $symbolic .= ($perms & 0x0004) ? 'r' : '-';
        $symbolic .= ($perms & 0x0002) ? 'w' : '-';
        $symbolic .= ($perms & 0x0001) ? (($perms & 0x0200) ? 't' : 'x') : (($perms & 0x0200) ? 'T' : '-');
        
        return $symbolic;
    }
    
    /**
     * Применяет фильтры к списку файлов
     */
    private function applyFilters(array &$files): void
    {
        $files = array_filter($files, function($file) {
            $path = $file['path'];
            $filename = $file['filename'];
            
            // 2.3-2.5 Исключаем файлы из определенных директорий
            foreach ($this->excludedDirs as $excludedDir) {
                if (strpos($path, $excludedDir) === 0) {
                    return false;
                }
            }
            
            // 2.6 Исключаем файлы, начинающиеся на .env но не равные .env
            if (strpos($filename, '.env') === 0 && $filename !== '.env') {
                return false;
            }
            
            // 2.7 Исключаем файлы с определенными расширениями
            foreach ($this->excludedExtensions as $ext) {
                if (substr($filename, -strlen($ext)) === $ext) {
                    return false;
                }
            }
            
            // Также исключаем по расширению .xml (уже в массиве, но для надежности)
            if (substr($filename, -4) === '.xml') {
                return false;
            }
            
            return true;
        });
        
        // Сбрасываем ключи массива
        $files = array_values($files);
    }
    
    /**
     * Определяет приоритет файла
     */
    private function getFilePriority(string $path): int
    {
        // 1. .env имеет наивысший приоритет 1000
        if (basename($path) === '.env' || substr($path, -4) === '/.env') {
            return 1000;
        }
        
        // 2. .yaml файлы имеют приоритет 900
        if (substr($path, -5) === '.yaml' || substr($path, -4) === '.yml') {
            return 900;
        }
        
        // 3. Если путь к файлу включает `Entity` файлы имеют приоритет 800
        if (stripos($path, '/Entity/') !== false || stripos($path, '/Entity') === strlen($path) - 7) {
            return 800;
        }
        
        // 3. Если путь к файлу включает `Entity` файлы имеют приоритет 800
        if (stripos($path, '/Repository/') !== false || stripos($path, '/Repository') === strlen($path) - 11) {
            return 750;
        }
        
        // 4. Если путь к файлу включает `Service` файлы имеют приоритет 700
        if (stripos($path, '/Service/') !== false || stripos($path, '/Service') === strlen($path) - 8) {
            return 700;
        }
        
        // 5. Прочие файлы имеют приоритет 0
        return 0;
    }
    
    /**
     * Сортирует файлы по приоритету (убывание)
     */
    private function sortByPriority(array &$files): void
    {
        usort($files, function($a, $b) {
            $priorityA = $this->getFilePriority($a['path']);
            $priorityB = $this->getFilePriority($b['path']);
            
            // Сортируем по убыванию приоритета
            if ($priorityA == $priorityB) {
                return 0;
            }
            
            return ($priorityA > $priorityB) ? -1 : 1;
        });
    }
    
    /**
     * Выводит список файлов в формате, аналогичном ls -la
     */
    public function printFileList(array $files): void
    {
        foreach ($files as $file) {
            echo $file['display_line'] . PHP_EOL;
        }
    }
}

// Использование
if (PHP_SAPI === 'cli') {
    $lister = new FileLister();
    
    // Получаем директорию из аргументов командной строки или используем текущую
    $directory = $argv[1] ?? '.';
    
    $files = $lister->getSortedFileList($directory);
    $lister->printFileList($files);
}
