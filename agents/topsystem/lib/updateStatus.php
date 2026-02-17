<?php
function updateStatus(array $config, array $statusReport):void
{
	echo "Call Update Status\n";
	$file = __DIR__ . '/../../00-NoAI-status.txt';
	$s = implode(N, $statusReport);
	file_put_contents($file, $s . "\n", FILE_APPEND);
}
