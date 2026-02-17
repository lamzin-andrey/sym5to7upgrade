<?php
function checkBasicTest(array $cfg, array &$report): bool
{
	// TODO remove this patch!
	$report[] = dt() . 'Не удалось очистить кэш проекта!';
	return false;
	
	$projectDir = $cfg['Sym7.4.5'];
	$a = _cacheClear($projectDir);
	if (!$a) {
		$report[] = dt() . 'Не удалось очистить кэш проекта!';
	}
	$b = _databaseUpdate($projectDir);
	
	if (!$b) {
		$report[] = dt() . 'Проблемы с обновлением базы!';
	}
	
	return ($a && $b);
}

function _cacheClear(string $projectDir):bool
{
	$stdout = __DIR__ . '/stdout.txt';
	$stderr = __DIR__ . '/stderr.txt';
	$cmd = "cd \"{$projectDir}\";php bin/console cache:clear > \"{$stdout}\"  2>\"{$stderr}\"";
	exec($cmd);
	$c = trim(file_get_contents($stderr));
	if (!$c) {
		return true;
	}
	return false;
}

function _databaseUpdate(string $projectDir):bool
{
	$stdout = __DIR__ . '/stdout.txt';
	$stderr = __DIR__ . '/stderr.txt';
	$cmd = "cd \"{$projectDir}\";php bin/console doctrine:schema:update --force > \"{$stdout}\"  2>\"{$stderr}\"";
	exec($cmd);
	$c = trim(file_get_contents($stderr));
	if (strpos($c, '[OK] Database schema updated successfully!') !== false) {
		return true;
	}
	return false;
}
