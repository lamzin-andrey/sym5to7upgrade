<?php
// TODO здесь в зависимости от расширения файла
//  меняем промпты агентов.
// Но так как пока менять негде, тут пока ничего не меняем.
// Если это не .env бросаем исключение.
function configureAiChat(array $cfg, string $path, array &$statusReport) : void
{
	$pi = pathinfo($path);
	$ext = $pi['extension'];
	echo "Call configureAiChat `$path`, ext = `{$ext}`\n";
	switch ($ext) {
		case 'env':
			echo "Will be configure for .env!\n";
			return;
		default:
			throw new Exception('Not standart file type' . $ext);
	}
	
}
