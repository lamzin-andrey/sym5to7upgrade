#!/usr/bin/env python3
import os
import stat
import pwd
import grp
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class FileLister:
    def __init__(self):
        self.excluded_dirs = ['vendor/', 'var/', '.idea/', 'test/', 'public/', 'bin/', 'assets/']
        self.excluded_extensions = ['.dist', '.xml', '.lock', '.txt']

    def get_sorted_file_list(self, directory: str = '.') -> List[str]:
        """
        Получает список файлов с сортировкой по приоритету
        Возвращает массив строк в формате ls -la
        """
        files = self._scan_directory_recursive(directory)
        files = self._apply_filters(files)
        files = self._sort_by_priority(files)
        
        return [file['display_line'] for file in files]

    def _scan_directory_recursive(self, directory: str) -> List[Dict]:
        """
        Рекурсивно сканирует директорию и собирает информацию о файлах
        """
        files = []
        base_path = os.path.abspath(directory)

        for root, dirs, filenames in os.walk(base_path):
            # Пропускаем исключенные директории
            rel_root = self._get_relative_path(root, base_path)
            if self._is_excluded_dir(rel_root):
                continue

            for filename in filenames:
                file_path = os.path.join(root, filename)
                rel_path = self._get_relative_path(file_path, base_path)

                file_info = self._get_file_info(file_path, rel_path)
                if file_info:
                    files.append(file_info)

        return files

    def _is_excluded_dir(self, path: str) -> bool:
        """Проверяет, находится ли путь в исключенной директории"""
        for excluded in self.excluded_dirs:
            if path.startswith(excluded):
                return True
        return False

    def _get_relative_path(self, absolute_path: str, base_directory: str) -> str:
        """Получает относительный путь файла"""
        try:
            rel_path = os.path.relpath(absolute_path, base_directory)
            return rel_path if rel_path != '.' else ''
        except ValueError:
            return absolute_path

    def _get_file_info(self, file_path: str, relative_path: str) -> Optional[Dict]:
        """Получает информацию о файле в формате ls -la"""
        try:
            file_stat = os.stat(file_path)
            file_name = os.path.basename(file_path)

            permissions = self._format_permissions(file_stat.st_mode)
            
            # Получаем имя владельца и группы
            try:
                owner = pwd.getpwuid(file_stat.st_uid).pw_name
            except (KeyError, ImportError):
                owner = str(file_stat.st_uid)

            try:
                group = grp.getgrgid(file_stat.st_gid).gr_name
            except (KeyError, ImportError):
                group = str(file_stat.st_gid)

            # Форматируем дату как в ls -la (пример: "Jan 15  2024")
            modified_time = datetime.fromtimestamp(file_stat.st_mtime)
            modified = modified_time.strftime("%b %d  %Y")

            display_line = (
                f"{permissions} {file_stat.st_nlink:2d} {owner:<8} {group:<8} "
                f"{file_stat.st_size:8d} {modified} {relative_path}"
            )

            return {
                'path': relative_path,
                'permissions': permissions,
                'links': file_stat.st_nlink,
                'owner': owner,
                'group': group,
                'size': file_stat.st_size,
                'modified': modified,
                'filename': file_name,
                'display_line': display_line
            }

        except (OSError, IOError):
            return None

    def _format_permissions(self, mode: int) -> str:
        """Форматирует права доступа в виде строки (как в ls -la)"""
        # Определяем тип файла (всегда файл, так как мы фильтруем директории)
        symbolic = '-'

        # Права владельца
        symbolic += 'r' if mode & stat.S_IRUSR else '-'
        symbolic += 'w' if mode & stat.S_IWUSR else '-'
        if mode & stat.S_IXUSR:
            symbolic += 's' if mode & stat.S_ISUID else 'x'
        else:
            symbolic += 'S' if mode & stat.S_ISUID else '-'

        # Права группы
        symbolic += 'r' if mode & stat.S_IRGRP else '-'
        symbolic += 'w' if mode & stat.S_IWGRP else '-'
        if mode & stat.S_IXGRP:
            symbolic += 's' if mode & stat.S_ISGID else 'x'
        else:
            symbolic += 'S' if mode & stat.S_ISGID else '-'

        # Права остальных
        symbolic += 'r' if mode & stat.S_IROTH else '-'
        symbolic += 'w' if mode & stat.S_IWOTH else '-'
        if mode & stat.S_IXOTH:
            symbolic += 't' if mode & stat.S_ISVTX else 'x'
        else:
            symbolic += 'T' if mode & stat.S_ISVTX else '-'

        return symbolic

    def _apply_filters(self, files: List[Dict]) -> List[Dict]:
        """Применяет фильтры к списку файлов"""
        filtered_files = []

        for file in files:
            path = file['path']
            filename = file['filename']

            # Проверяем исключенные директории
            if self._is_excluded_dir(path):
                continue

            # Исключаем файлы, начинающиеся на .env но не равные .env
            if filename.startswith('.env') and filename != '.env':
                continue

            # Исключаем файлы с определенными расширениями
            if any(filename.endswith(ext) for ext in self.excluded_extensions):
                continue

            filtered_files.append(file)

        return filtered_files

    def _get_file_priority(self, path: str) -> int:
        """Определяет приоритет файла"""
        basename = os.path.basename(path)

        # 1. .env имеет наивысший приоритет 1000
        if basename == '.env':
            return 1000

        # 2. .yaml файлы имеют приоритет 900
        if path.endswith(('.yaml', '.yml')):
            return 900

        # 3. Файлы в Entity имеют приоритет 800
        if '/Entity/' in path or path.endswith('/Entity'):
            return 800

        # 4. Файлы в Repository имеют приоритет 750
        if '/Repository/' in path or path.endswith('/Repository'):
            return 750

        # 5. Файлы в Service имеют приоритет 700
        if '/Service/' in path or path.endswith('/Service'):
            return 700

        # 6. Прочие файлы имеют приоритет 0
        return 0

    def _sort_by_priority(self, files: List[Dict]) -> List[Dict]:
        """Сортирует файлы по приоритету (убывание)"""
        return sorted(
            files,
            key=lambda x: self._get_file_priority(x['path']),
            reverse=True
        )


# Использование
#if __name__ == '__main__':
#    lister = FileLister()
#    
#    # Получаем директорию из аргументов командной строки или используем текущую
#    directory = sys.argv[1] if len(sys.argv) > 1 else '.'
#   
#    file_list = lister.get_sorted_file_list(directory)
#    
#    # Выводим список файлов
#    for line in file_list:
#        print(line)
