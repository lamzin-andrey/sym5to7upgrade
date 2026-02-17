<?php
define('PROJECT_PATH', '/opt/lampp/htdocs/hello84.lan/www/sp');

function main()
{
	$tpl = file_get_contents(__DIR__ . '/guide-tpl.md');
	$lines = explode("\n", $tpl);
	$prevLine = null;
	$path = "";
	foreach($lines as $k => $s) {
		if (isStartCodeBlock($s, strval($prevLine), $lines, $k, $path)) {
			$file = PROJECT_PATH . '/' . $path;
			if (file_exists($file)) {
				$c = file_get_contents($file);
			} else {
				$c = 'File not found!';
			}
			$s = "$s\n$c\n";
			$lines[$k] = $s;
		}
		$prevLine = $s;
	}
	file_put_contents(__DIR__ . '/guide.md', implode("\n", $lines));
}

function isStartCodeBlock(string $s, string $prevLine, array $lines, int $i, string &$path):bool
{
	$s = trim($s);
	$inner = "";
	if (strpos($s, '```') === 0 && $s != '```') {
		$path = extractPath($prevLine);
		$sz = count($lines);
		for ($j = $i + 1; $j < $sz; $j++) {
			$q = trim($lines[$j]);
			if (strpos($q, '```') === 0 && $q === '```') {
				break;
			}
			$inner .= $q;
		}
		if (trim($inner) == '' && $path) {
			return true;
		}
	}
	return false;
}

function extractPath(string $prevLine):string
{
	$a = explode('`', $prevLine);
	if (count($a) == 3) {
		return trim($a[1]);
	}
	
	return '';
}

main();
