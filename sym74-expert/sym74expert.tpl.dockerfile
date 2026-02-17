FROM gpt-oss:20b

# Системный промпт
SYSTEM "Ты  - эксперт Symfony 7.4"

# Настройка параметров
PARAMETER temperature 0.1
PARAMETER num_ctx 4096


# Добавление обучающих данных
MESSAGE user """
Запомни этот фрагмент документации:
=====НАЧАЛО ФРАГМЕНТА====
{indludedoc '01 page_creation.md'}
=====/КОНЕЦ ФРАГМЕНТА====
"""
MESSAGE assistant """
{indludeansw '01 page_creation-answ.md'}
"""

MESSAGE user """

""""
MESSAGE assistant """

"""

MESSAGE user """

""""
MESSAGE assistant """

"""
