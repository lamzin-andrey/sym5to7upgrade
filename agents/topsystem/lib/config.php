<?php
define('N', "\n");

@date_default_timezone_set('Europe/Moscow');

function dt():string
{
	return date("Y-m-d H:i:s ");
}

$config = [
	'Sym5.0.2' => '/opt/lampp7.4.28/htdocs/mh.loc/www/sp/',
	'Sym7.4.5' => '/opt/lampp/htdocs/hello843.lan/www/sp/',
	'basic_url' => 'http://hello843.lan/sp/public',
	'path_to_input' => __DIR__ . '/../../input',
];
