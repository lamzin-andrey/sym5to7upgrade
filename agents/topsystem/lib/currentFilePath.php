<?php
function getCurrentFilePath(array $cfg, array &$report, int $inc = 0):string
{
	echo "Call getCurrentFilePath\n";
	$listFile = $cfg['path_to_input'] . '/ls.txt';
	$offsetFile = $cfg['path_to_input'] . '/offset.txt';
	if (file_exists($listFile) && file_exists($offsetFile)) {
		$offset = intval(file_get_contents($offsetFile));
		$ls = explode(N, file_get_contents($listFile));
		if (isset($ls[$offset + $inc])) {
			$shortName = parseLsOutLine($ls[$offset + $inc]);
			$srcFilePath = $cfg['Sym5.0.2'] . '/' . $shortName;
			if (file_exists($srcFilePath)) {
				if ($inc > 0) {
					$offset++;
					file_put_contents($offsetFile, $offset);
				}
				return $shortName;
			} else {
				$report[] = dt() . 'Не найден ' . $srcFilePath;
			}
		} else {
			$report[] = dt() . 'Не найден offset в ls';
		}
	} else {
		$report[] = dt() . 'Не существует один из двух файлов';
	}
	return "";
}


function parseLsOutLine(string $s):string
{
	$a = explode(' ', $s);
	$b = [];
	foreach ($a as $str) {
		$str = trim($str);
		if ($str) {
			$b[] = $str;
		}
	}
	$a = [];
	for ($i = 8; $i < count($b); $i++) {
		$a[] = $b[$i];
	}
	return implode(' ', $a);
}
