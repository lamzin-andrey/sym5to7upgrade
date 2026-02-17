import os
from scandir import FileLister

STDOUT_FILE = "executor/stdout.txt"
STDERR_FILE = "executor/stderr.txt"
SYM5_PROJECT_DIR = '/opt/lampp7.4.28/htdocs/mh.loc/www/sp'
SYM7_PROJECT_DIR = '/opt/lampp/htdocs/hello843.lan/www/sp'


def tool_scan_sym5_project()->list:
	lsc = ""
	k = 0
	cat = os.path.dirname(__file__) + "/../input"
	ls = f"{cat}/ls.txt"
	with open(ls, 'r', encoding = "UTF-8") as lsf:
		lsc = lsf.read()
		k += 1
		lsf.close();
	
	r = []
	if k != 1:
		return r
	
	a = lsc.split("\n")
	for s in a:
		s = _extractFilepath(s)
		r.append(s)
		
	return r

def tool_scan_sym7_project()->list:
	lister = FileLister()
	raw = lister.get_sorted_file_list(SYM7_PROJECT_DIR)
	ls = []
	for i in raw:
		ls.append(_extractFilepath(i))
	return ls
		

def tool_read_sym7_file(filename:str)->str:
	if filename.find('/') == 0:
		return "Bad filename!";
	if filename.find('./') != -1:
		return "Bad filename!";
	r = "File not found!"
	if os.path.exists(SYM7_PROJECT_DIR + f"/{filename}"):
		with open(SYM7_PROJECT_DIR + f"/{filename}", 'r', encoding = "UTF-8") as f:
			r = f.read();
			f.close()
	return r;
	
def tool_write_sym7_file(filename:str, content:str)->str:
	if filename.find('./') != -1:
		return "Bad filename!";
	if filename.find('/') == 0:
		return "Bad filename!";
	r = "File not found!"
	_filename = SYM7_PROJECT_DIR + f"/{filename}"
	cat = os.path.dirname(_filename)
	print(f"Wil create {cat}")
	os.makedirs(cat, exist_ok = True)
	with open(_filename, 'w', encoding = "UTF-8") as f:
		f.write(content);
		f.close()
	return r;

def tool_git_get_status()->list:
	"""
	Запускает git status в каталоге проекта Symfony 7.
	Возвращает массив, где 0 - выполненная команда, 1 - STDOUT, 2 - STDERR
	"""
	cmd = 'git status'
	_file = "executor/u.sh"
	with open(_file, 'w', encoding='UTF-8') as f:
		f.write(f"#!/bin/bash\ncd {SYM7_PROJECT_DIR}/..; " + cmd + "\n")
		f.close()
	shell = f"{_file}>{STDOUT_FILE} 2>{STDERR_FILE}"
	os.system(shell)
	r = []
	r.append(cmd)
	with open(STDOUT_FILE, 'r', encoding='UTF-8') as f:
		r.append(f.read())
		f.close()
	with open(STDERR_FILE, 'r', encoding='UTF-8') as f:
		r.append(f.read())
		f.close()
	#if str(r[1]).find('[OK] Cache for the') != -1 and str(r[2]).find('was successfully cleared') != -1:
	#	r.append('1')
	#else:
	#	r.append('2')
	#return r

def tool_bin_console(cmd:str)->list:
	if cmd.find("php bin/console") != 0:
		raise Exception("Команда должна начинаться с composer!")
	_file = "executor/u.sh"
	with open(_file, 'w', encoding='UTF-8') as f:
		f.write(f"#!/bin/bash\ncd {SYM7_PROJECT_DIR}; " + cmd + "\n")
		f.close()
	shell = f"{_file}>{STDOUT_FILE} 2>{STDERR_FILE}"
	os.system(shell)
	r = []
	r.append(cmd)
	with open(STDOUT_FILE, 'r', encoding='UTF-8') as f:
		r.append(f.read())
		f.close()
	with open(STDERR_FILE, 'r', encoding='UTF-8') as f:
		r.append(f.read())
		f.close()
	if str(r[1]).find('[OK] Cache for the') != -1 and str(r[2]).find('was successfully cleared') != -1:
		r.append('1')
	else:
		r.append('2')
	return r
	
def tool_composer(cmd:str)->list:
	if cmd.find("composer") != 0:
		raise Exception("Команда должна начинаться с composer!")
	_file = "executor/u.sh"
	with open(_file, 'w', encoding='UTF-8') as f:
		f.write(f"#!/bin/bash\ncd {SYM7_PROJECT_DIR}; " + cmd + "\n")
		f.close()
	shell = f"{_file}>{STDOUT_FILE} 2>{STDERR_FILE}"
	os.system(shell)
	r = []
	r.append(cmd)
	with open(STDOUT_FILE, 'r', encoding='UTF-8') as f:
		r.append(f.read())
		f.close()
	with open(STDERR_FILE, 'r', encoding='UTF-8') as f:
		r.append(f.read())
		f.close()
	if str(r[2]).find('Executing script cache:clear [OK]') != -1 and str(r[2]).find('No security vulnerability advisories found') != -1:
		r.append('1')
	else:
		r.append('2')
	return r

def tool_read_sym5_file(filename:str)->str:
	if filename.find('/') != -1:
		return "Bad filename!";
	r = "File not found!"
	if os.path.exists(SYM5_PROJECT_DIR + f"/{filename}"):
		with open(SYM5_PROJECT_DIR + f"/{filename}", 'r', encoding = "UTF-8") as f:
			r = f.read();
			f.close()
	return r;

def tool_get_order_file() -> dict:
	"""
		n - какой по счету файл из списка team сейчас обрабатывает, processedList - список уже обработанных файлов, unprocessedList - список ещё не обработанных файлов
	"""
	cat = os.path.dirname(__file__) + "/../input"
	ls = f"{cat}/ls.txt"
	offset = f"{cat}/offset.txt"
	
	lsc = ""
	k = 0
	with open(ls, 'r', encoding = "UTF-8") as lsf:
		lsc = lsf.read()
		k += 1
		lsf.close();
	
	offc = ""
	with open(offset, 'r', encoding = "UTF-8") as of:
		offc = of.read()
		of.close();
		k += 1
	r = {
			"n": -1,
			"processedList": [],
			"unprocessedList": [],
			"status": "Files not found",
			"total": -1
		}
	if k != 2:
		return r
	
	a = lsc.split("\n")
	r["status"] = "ok"
	r["total"] = len(a)
	N = int(offc)
	i = 0
	for s in a:
		s = _extractFilepath(s)
		if i < N:
			r["processedList"].append(s)
		else:
			r["unprocessedList"].append(s)
		i += 1
		
	return r
	

def _extractFilepath(s:str)->str:
	a = s.split(" ")
	b = []
	for i in a:
		q = str(i).strip()
		if len(q):
			b.append(q)
	
	k = 0
	ar = []
	for i in b:
		if k > 7:
			ar.append(i)
		k += 1
	ar.reverse()
	
	return " ".join(ar)

# ?
def tool_get_last_outlog() -> list:
	r = ["", ""]
	if os.path.exists(STDOUT_FILE):
		with open(STDOUT_FILE, 'r', encoding = 'UTF-8') as f:
			r[0] = f.read()
			f.close()
	if os.path.exists(STDERR_FILE):
		with open(STDERR_FILE, 'r', encoding = 'UTF-8') as f:
			r[1] = f.read()
			f.close()
	return r


# ?	
def tool_exec_code(pycode:str):
	_file = "executor/u.py"
	with open(_file, 'w', encoding='UTF-8') as f:
		f.write(pycode)
		f.close()
	cmd = f"python3 {_file}>{STDOUT_FILE} 2>{STDERR_FILE}"
	os.system(cmd)
