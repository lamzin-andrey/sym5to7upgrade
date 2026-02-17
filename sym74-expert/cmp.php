<?php
/**
 * Создаёт "простыню" обучающих примеров
 * Если файл документации есть в Sym7.4-doc то сразу берет его контент.
 * Если файл ответа есть в Sym7.4-doc-responses то сразу берет его контент.
 *  Если файлов нет, то оставляет фрагмент вида {indludedoc '01 page_creation.md'} или {indludeansw '01 page_creation-answ.md'}
 * */
define('OUTPUT_SHORTNAME', 'sym74expert.qa-part.dockerfile');
function main() {
	$docDir = __DIR__ . '/../Sym7.4-doc';
	$ls = scandir($docDir);
	$r = '';
	$i = 0;
	foreach ($ls as $f) {
		if ($f == '.' || $f == '..' || $i > 23) {
			continue;
		}
		$file = "{$docDir}/$f";
		$tpl = getQATpl();
		$userMsg = getUserMsg($file);
		$assistantMsg = getAssistantMsg($file);
		$s = str_replace('{indludedoc}', $userMsg, $tpl);
		$s = str_replace('{indludeansw}', $assistantMsg, $s);
		$r .= $s;
		$i++;
	}
	file_put_contents(__DIR__ . '/' . OUTPUT_SHORTNAME, $r);
}

function getAssistantMsg(string $file):string
{
	$responseDir = __DIR__ . '/../Sym7.4-doc-responses';
	$a = pathinfo($file);
	$basename = $a['basename'];
	$basename = str_replace('.md', '-answ.md', $basename);
	$file = "{$responseDir}/{$basename}";
	if (file_exists($file)) {
		return file_get_contents($file);
	}
	
	return "{indludeansw '{$basename}'}";
}

function getUserMsg(string $file):string
{
	if (file_exists($file)) {
		return file_get_contents($file);
	}
	$a = pathinfo($file);
	$basename = $a['basename'];
	return "{indludedoc '{$basename}'}";
}

function getQATpl():string
{
	return "MESSAGE user \"\"\"
Запомни этот фрагмент документации:
=====НАЧАЛО ФРАГМЕНТА====
{indludedoc}
=====/КОНЕЦ ФРАГМЕНТА====
\"\"\"
MESSAGE assistant \"\"\"
{indludeansw}
\"\"\"

";
}

main();
