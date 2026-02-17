from symfony_upgrade_task_tools import *


def test_tool_bin_console():
	streams = tool_bin_console("php bin/console cache:clear")
	print("CMD:\n" + streams[0] + "\n\n")
	print("STDOUT:\n" + streams[1] + "\n\n========\n\n")
	print("STDERR:\n" + streams[2] + "\n\n========\n\n")
	print("SUCCESS: " + streams[3] + "\n")

def test_tool_composer():
	streams = tool_composer("composer require symfony/security-bundle")
	print("CMD:\n" + streams[0] + "\n\n")
	print("STDOUT:\n" + streams[1] + "\n\n========\n\n")
	print("STDERR:\n" + streams[2] + "\n\n========\n\n")
	print("SUCCESS: " + streams[3] + "\n")

def test_tool_write_sym7_file():
	tool_write_sym7_file('bar/baz/bus/hello.txt', "Hello World!\nYellow submarine\n")

def test_tool_scan_sym5_project():
	c = tool_scan_sym5_project()
	print(c)

def test_tool_scan_sym7_project():
	c = tool_scan_sym7_project()
	print(c)

def test_tool_read_sym7_file():
	c = tool_read_sym7_file(".env")
	print(c)

def test_tool_read_sym5_file():
	c = tool_read_sym5_file(".env")
	print(c)

def test_tool_get_order_file():
	r = tool_get_order_file()
	print(r["status"])
	print(r["processedList"])
		

def test_tool_get_last_outlog():
	r = tool_get_last_outlog()
	print(f"STDOUT: {r[0]}\n\n")
	print(f"STDERR: {r[1]}\n\n")


	
def test_tool_exec_code():
	tool_exec_code('print("Hello tool exec\\n")')
	print("Done")

#test_tool_get_last_outlog()
#test_tool_exec_code()
test_tool_get_order_file()
test_tool_read_sym5_file()
test_tool_read_sym7_file()
test_tool_scan_sym7_project()
test_tool_scan_sym5_project()
#test_tool_write_sym7_file()
#test_tool_composer()
test_tool_bin_console()
