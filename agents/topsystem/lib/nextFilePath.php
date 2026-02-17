<?php
function getNextFilePath(array $cfg, array &$report): string
{
	echo "Call getNextFilePath\n";
	return getCurrentFilePath($cfg, $report, 1);
}
