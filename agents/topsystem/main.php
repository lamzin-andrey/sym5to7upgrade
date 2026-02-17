<?php
include_once __DIR__ . '/lib/all.php';
function main(array $config) {
	$statusReport = [];
	$r = checkBasicTest($config, $statusReport); // TODO удалить patch
	if ($r) {
		$path = getNextFilePath($config, $statusReport);
	} else {
		$path = getCurrentFilePath($config, $statusReport);
	}
	
	if ($path) {
		configureAiChat($config, $path, $statusReport);// TODO здесь надо дописать конфигурацию, пока перешел к созданию системы агентов для .env
		updateStatus($config, $statusReport);// TODO
		runAI($config, $statusReport);// TODO
		updateStatus($config, $statusReport);// TODO
	} else {
		$statusReport[] = dt() . "Не удалось получить предыдущий или следующий файл";
		updateStatus($config, $statusReport);
	}
}

main($config);
