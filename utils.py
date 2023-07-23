#!/usr/bin/python

import argparse
import ast
import boto3
import colorama
import csv
import datetime
import inspect
import json
import lorem
import operator
import os
import platform
import random
import sys
import textwrap
import tomllib
import uuid
import yaml

from colorama import init as colorama_init
from colorama import Fore
from colorama import Style
from datetime import date, datetime, timezone, timedelta
from inspect import getframeinfo, stack
from io import StringIO
from rich.console import Console

#### Initilize
console = Console()

colorama_init()
if platform.system() == 'Windows': 
    from colorama import just_fix_windows_console
    just_fix_windows_console()

# Get Config
CFG_UTILS = {}
if os.path.isfile('config.toml'):
    try:
        with open('config.toml',"rb") as f:
            CFG_UTILS = tomllib.load(f)
    except Exception as err:
        print("ERROR: Unable to load 'config.toml' will use Env Var and defaults")    

# Set Env Var or Config or Default
CACHE_PATH = os.environ.get('CACHE_PATH', CFG_UTILS.get('CACHE_PATH'))
LOGLEVEL = os.environ.get('LOGLEVEL', CFG_UTILS.get('LOGLEVEL', 'WARNING'))
COLORED = os.environ.get('COLORED', CFG_UTILS.get('COLORED'))
UNITTEST = os.environ.get('UNITTEST', CFG_UTILS.get('UNITTEST'))

NUM_SPC = CFG_UTILS.get('NUM_SPC', 4)
INDENT = CFG_UTILS.get('INDENT', 2)
IND_SPC = CFG_UTILS.get('IND_SPC', ' '*INDENT)
TO_LEN = CFG_UTILS.get('TO_LEN', 90)
REP = CFG_UTILS.get('REP', '#')

#### Log Mangement
bLevel = bTrace = bDebug = bInfo = bWarning = bError = bCritical = True
bLevel    = LOGLEVEL
bTrace    = LOGLEVEL in [ 'TRACE' ]
bDebug    = LOGLEVEL in [ 'DEBUG', 'TRACE' ]
bInfo     = LOGLEVEL in [ 'SUCCESS', 'INFO', 'DEBUG', 'TRACE' ]
bWarning  = LOGLEVEL in [ 'WARN', 'WARNING', 'SUCCESS', 'INFO', 'DEBUG', 'TRACE' ]
bError    = LOGLEVEL in [ 'ERROR', 'WARN', 'WARNING', 'SUCCESS', 'INFO', 'DEBUG', 'TRACE' ]
bCritical = LOGLEVEL in [ 'CRITICAL', 'ERROR', 'WARN', 'WARNING', 'SUCCESS', 'INFO', 'DEBUG', 'TRACE' ]

def log_levels():
    return [
         'TRACE',
         'DEBUG',
         'INFO',
         'WARNING',
         'ERROR',
         'CRITICAL',
    ]

def log_functions():
    return [
        'trace', 
        'debug', 
        'info', 
        'success', 
        'warning', 
        'error', 
        'iAbort', 
        'sysExit',
    ]

def trace(*args, **kwargs): 
    caller = getframeinfo(stack()[1][0])
    if bTrace: print( iColor('TRACE:', 'iYellow'), 
                     f'File {caller.filename}, line {caller.lineno}', 
                     *args, file=sys.stderr, **kwargs )

def debug(*args, **kwargs): 
    caller = getframeinfo(stack()[1][0])
    if bDebug: print( iColor('DEBUG:', 'iYellow'), 
                     f'File {caller.filename}, line {caller.lineno}', 
                     *args, file=sys.stderr, **kwargs )

def info(*args, **kwargs): 
    caller = getframeinfo(stack()[1][0])
    if bInfo: print( iColor('INFO:', 'iGreen'), 
                    f'File {caller.filename}, line {caller.lineno}', 
                    *args, file=sys.stderr, **kwargs )

def success(*args, **kwargs): 
    caller = getframeinfo(stack()[1][0])
    if bInfo: print(iColor('SUCCESS:', 'iGreen'), 
                    f'File {caller.filename}, line {caller.lineno}', 
                    *args, file=sys.stderr, **kwargs )

def warning(*args, **kwargs): 
    caller = getframeinfo(stack()[1][0])
    if bWarning: print( iColor('WARNING:', 'iRed'), 
                        f'File {caller.filename}, line {caller.lineno}', 
                        *args, file=sys.stderr, **kwargs )

def error(*args, **kwargs): 
    caller = getframeinfo(stack()[1][0])
    if bError: print( iColor('ERROR:', 'iRed'), 
                     f'File {caller.filename}, line {caller.lineno}', 
                     *args, file=sys.stderr, **kwargs )

def iAbort(*args, **kwargs): 
    caller = getframeinfo(stack()[1][0])
    if bCritical: print( iColor('ABORT:', 'iRed'), 
                        f'File {caller.filename}, line {caller.lineno}', 
                        *args, file=sys.stderr, **kwargs )
    if UNITTEST: return 
    sys.exit(1)

def sysExit(*args, **kwargs): 
    caller = getframeinfo(stack()[1][0])
    if bCritical: print( iColor('EXIT:', 'iGreen'), 
                        f'File {caller.filename}, line {caller.lineno}', 
                        *args, file=sys.stderr, **kwargs )
    if UNITTEST: return 
    sys.exit(0)

def get_caller_lineno():
    '''Returns the caller line number'''
    frame, _, lineno, _, _, _ = inspect.stack()[1]
    return lineno

def isDebug(): return bDebug
def isTrace(): return bTrace

def isFile(file): return os.path.isfile(file)
def isFolder(path): return os.path.exists(path)

def whichLog(): return bLevel
def whichPlatform(): return platform.system()

# Api

def isVenv(): return 'VIRTUAL_ENV' in os.environ
def isLocal(): return 'bamdad' in cur_dir()['Path'] 
def get_host_data(): return {'fqdn': '0.0.0.0'}


#### Folder Management
def cur_dir():
    caller_frame = inspect.stack()[1]
    file = caller_frame.filename
    fullPath = os.path.realpath(file)
    path, filename = os.path.split(fullPath)
    res = {
        'CWD': os.getcwd(),
        'Path': path,
        'File': file,
        'FileName': filename,
        'Name': os.path.splitext(filename)[0],
        'Platform': platform.system(),
    }
    for k in res.keys():
        res[k] = uni_path(res[k])
    return res

def cur_file(add_path=None, prefix=None):
    add_path = add_path+'/' if add_path else ''
    prefix = prefix+'-' if prefix else ''
    caller_frame = inspect.stack()[1]
    file = caller_frame.filename
    fullPath = os.path.realpath(file)
    path, filename = os.path.split(fullPath)
    res = os.path.splitext(filename)[0]
    return add_path+prefix+res

def dot_path(path):
    return path.replace('\\','/').replace('/./','/').replace('/','.')

def mk_folder(path):
    if not os.path.exists(path):
        os.makedirs(path)

def rm_empty_folder(path):
    if not os.path.exists(path): return
    folders = list(os.walk(path))
    for folder in folders:
        # print ('all folder ->', folder)
        if not folder[2]:
            os.rmdir(folder[0])

def uni_path(path=''): 
    return path.replace('\\','/').replace('/./','/')

#### Print util
def cspace(string, width=3, trunk=False):
    '''Returns center aligned string to width, trunk cuts extra chars after width'''
    if len(str(string)) > width and trunk: return str(string)[:(width-3)]+'...'
    return str(string).center(width) if len(str(string)) <= width else str(string)

def lspace(string, width=3, trunk=False):
    if len(str(string)) > width and trunk: return str(string)[:(width-3)]+'...'
    '''Returns left aligned string to width, trunk cuts extra chars after width'''
    return  ' '*(width-len(str(string))) + str(string) if len(str(string)) < width else str(string)

def ndigits(string, width=3):
    '''Returns zero leading string or num'''
    return  '0'*(width-len(str(string))) + str(string) if len(str(string)) < width else str(string)

def rspace(string, width=3, trunk=False):
    if len(str(string)) > width and trunk: return str(string)[:(width-3)]+'...'
    '''Returns right aligned string to width, trunk cuts extra chars after width'''
    return str(string) + ' '*(width-len(str(string))) if len(str(string)) < width else str(string)

def progress_print(counter=8, indent=8, limit=88, char='.'):
    if counter == indent: sys.stdout.write(' '*indent)
    counter += 1
    if counter > limit:
        print()
        counter = indent
    else:
        sys.stdout.write('.')
    sys.stdout.flush()
    return counter

def ppwide(string=REP, rep=REP, width=TO_LEN):
    print(to_len(string, rep=rep, width=width))

def to_space(string, width=3):
    return  ' '*(width-len(str(string))) + str(string) if len(str(string)) < width else str(string)

def to_len(char: str, **kwargs) -> str:
    '''Returns string followed by a space and dashed to desired space
    
    Args:
        char (str | int): input string. If is single character then output is its replication.
        
    **kwargs:
        rep (str): character to replicate to the desired width. Default '-'.
        width (int): desired width. Default 90.

    Returns:
        Returns string followed by a space and desired replication character to desired space
    '''
    rep = kwargs.get('rep', REP)
    width = kwargs.get('width', TO_LEN)
    spc = ' '
    if len(str(char)) == 1:
        rep = spc = char
    return f"{str(char)}{spc}{rep*(width-len(str(char))-1)}" if len(char) < width else char

def colors():
    return [
        'Black',    # Black
        'Gray',     # Gray
        'Red',      # Red
        'Green',    # Green
        'Yellow',   # Yellow
        'Blue',     # Blue
        'Magenta',  # Magenta
        'Cyan',     # Cyan
        'White',    # White
        'iBlack',   # Light Black
        'iGray',    # Light Gray
        'iRed',     # Light Red
        'iGreen',   # Light Green
        'iYellow',  # Light Yellow
        'iBlue',    # Light Blue
        'iMagenta', # Light Magenta
        'iCyan',    # Light Cyan
        'iWhite',   # Light White
    ]

def iColors():
    return [ 
        'LIGHTBLACK_EX',
        'LIGHTRED_EX',
        'LIGHTGREEN_EX',
        'LIGHTYELLOW_EX',
        'LIGHTBLUE_EX',
        'LIGHTMAGENTA_EX',
        'LIGHTCYAN_EX',
        'LIGHTWHITE_EX',
    ]

def cStyles():
    return [
        'DIM', 
        'NORMAL', 
        'BRIGHT',
    ]

def iColor(string:str | int, color:str, cStyle:str='Normal'):
    '''Returns color formated string to use in print()

    Args:
        string (str | int): input string
        color (str): one of 'Black' 'Gray' 'Red' 'Green' 'Yellow' 'Blue' 'Magenta' 'Cyan' 'White' 'iBlack' 'iGray' 'iRed' 'iGreen' 'iYellow' 'iBlue' 'iMagenta' 'iCyan' 'iWhite'
        cStyle (str): one of 'DIM' 'NORMAL' 'BRIGHT'. Default 'NORMAL' 

    Caution:
        Do not use log like trace or error here since it causes infinite loop
    '''
    if COLORED is None: return string

    iLocals = locals()
    ln = get_caller_lineno()-14 # go back to the function name
    string = str(string)

    cTitle = color.title()
    if cTitle[0:1] == 'I': cTitle = color[0:1].lower()+color[1:].title()
    cTitle = cTitle.replace('Gray', 'Black')
    cTitle = cTitle.replace('iGray', 'iBlack')

    sColor = None
    paint = None
    nc = getattr(Style, 'RESET_ALL')
    if cTitle[0:1] == 'i':
        sColor = f'LIGHT{cTitle[1:].upper()}_EX'
        if sColor in iColors():
            paint = getattr(Fore, sColor)
    elif cTitle in colors():
        paint = getattr(Fore, cTitle.upper())
    
    styles = [ 'DIM', 'NORMAL', 'BRIGHT' ]
    if cStyle.upper() in styles: 
        sString = cStyle.title()
    else:
        sString = 'NORMAL' # set to default for invalid entry
    cStyle = getattr(Style, cStyle.upper())
   
    if isTrace():
        caller = getframeinfo(stack()[1][0])
        this = inspect.stack()[0][3]
        if caller.function not in log_functions():
            iStyle = getattr(Style, 'NORMAL')
            iPaint = getattr(Fore, 'YELLOW')
            trace_log = {
                'Color' : color,
                'cTitle': cTitle,
                'sColor': sColor,
                'cStyle': sString,
                'paint': paint,
                'string': string,
                'nc': nc,
            }
            print(f'{iPaint}{iStyle}TRACE:{nc} File {caller.filename}, line {caller.lineno}', file=sys.stderr)
            print(' '*6, f'1. Calling line {ln}: {this}({iLocals})', file=sys.stderr)
            print(' '*6, f'2. Process: {trace_log}', file=sys.stderr)
            print(' '*6, f'3. Returns: {paint}{cStyle}{string}{nc}', file=sys.stderr)

    if paint:
        return f"{paint}{cStyle}{string}{nc}"
    
    return string

def incolor(string, color, cStyle='Normal'):
    '''Identical to iColor() for backward compatiblity'''
    return incolor(string, color, cStyle='Normal')

def triStateColor(string, cond=None):
    '''Return string in iGreen, iRed or iYellow if cond is True, False or else'''
    if cond == True:
        return iColor(string, 'iGreen')
    if cond == False:
        return iColor(string, 'iRed')
    
    return iColor(string, 'iYellow')

def rColor(string, color, cStyle=''):
    '''Returns rich color only usable with console.print()'''
    if COLORED is None: return string

    cTitle = color.title()
    if cTitle[0:1] == 'I': cTitle = color[0:1].lower()+color[1:].title()
    if cTitle not in colors(): return string

    styles = [ 'b', 'u' ]
    if cStyle and cStyle not in styles: cStyle = ''

    color = color.lower()
    if color in [ 'blue', 'iblue' ] :
        color = 'dodger_blue1'
    
    if color[0:1] == 'i':
        color = 'bright_'+color[1:]
    if 'gray' in color: color = color.replace('gray', 'black')
    if color == 'yellow': color = f'color({11})'
    if color == 'magenta': color = f'color({13})'
    color = color.strip()
    string = f'[{color} {cStyle}]{string}'
    return string 

# File Management
def rm_file(file):
    if os.path.isfile(file):
        os.remove(file)
    return os.path.isfile(file)

def file_read_lines(my_file) -> list:
    try:
        with open(my_file) as file:
            rs = file.readlines()
            res = []
            for r in rs:
                r = r.replace('\r\n','').replace('\n','').strip()
                res.append(r)
            return res
    except Exception as err:
        error('utils.file_read_lines, file:', my_file, err)
    return []
    
def file_append_line(my_file, line):
    try:
        with open(my_file, 'a') as file:
            file.write(str(line)+'\n')
            return True
    except Exception as err:
        error('utils.file_append_line, file:', my_file, 'line:', line, 'error:', err)
        return False

def get_file(my_file):
    try:
        with open(my_file, 'r') as file:
            res = file.read()
            return res
    except Exception as err:
        error('utils.get_file, file:', my_file, 'error:', err)
        return False # type: ignore

def put_file(my_file, data):
    try:
        with open(my_file, 'w') as file:
            file.write(str(data)+'\n')
            return True
    except Exception as err:
        error('utils.put_file, file:', my_file, 'data:', data, 'error:', err)
        return False

def get_csv(my_file):
    res = []
    warning('utils.get_csv::file', my_file)
    try:
        with open(my_file, newline='') as file:
            rs = csv.reader(file, quoting=csv.QUOTE_ALL)
            for r in rs:
                res.append(r)
            return res
    except Exception as err:
        error('utils.get_csv, file:', my_file, 'error:', err)
        return []

def put_csv(my_file, data):
    """CSV file writer
    
    Params:
        file (str):
            csv_file.csv
        data: [
            {key: val, key1: val1, ...}, # each row items
            {key: val, key1: val1, ...}, # each row items
        ]
        
    Returns True or False
    """
    try:
        with open(my_file, 'w', newline='') as file:
            writer = csv.writer(file)
            i = 0
            for rs in data:
                if i == 0:
                    header = rs.keys()
                    writer.writerow(header)
                    trace(rs.keys())
                i += 1
                writer.writerow(rs.values())
        return True
    except Exception as err:
        error('utils.put_csv, file:', my_file, 'error:', err)
        return False

def get_json(my_file: str):
    try:
        with open(my_file, 'r') as file:
            res = json.load(file)
        return res
    except Exception as err:
        error('utils.get_json, file:', my_file, 'error:', err)
        return {}

def put_json(my_file, my_data, minify=False):
    try:
        with open(my_file, 'w') as file:
            if minify:
                json.dump(my_data, file, default=str, sort_keys=False)
            else:
                json.dump(my_data, file, indent=4, default=str, sort_keys=False)
        return True
    except Exception as err:
        error('utils.put_json, file:', my_file, 'error:', err)
        return False
              
def get_yaml(my_file: str):
    try:
        with open(my_file, 'r') as file:
            res = yaml.safe_load(file)
        return res
    except Exception as err:
        error('utils.get_yaml, file:', my_file, 'error:', err)
        return ''

class NoAliasDumper(yaml.SafeDumper):
    '''Yaml Safe dupmer class'''
    def ignore_aliases(self, data):
        return True
    
def put_yaml(my_file, my_data):
    try:
        with open(my_file, 'w') as file:
            res = yaml.dump(my_data, file, Dumper=NoAliasDumper)
        return True
    except Exception as err:
        error('utils.put_yaml, file:', my_file, 'error:', err)
        return False

def pjson(data, indent: int=INDENT) -> str:
    '''Retuens json dump string of input'''
    return json.dumps(data, indent=INDENT, default=str)

def pyaml(data, indent: int=INDENT) -> str:
    '''Returns yaml dump string of input'''
    return yaml.dump(data, indent=INDENT, Dumper=NoAliasDumper)

def ppjson(data): print(pjson(data))
def ppyaml(data): print(pyaml(data))

def printl(char: str, **kwargs) -> None:
    print(to_len(char, **kwargs))

def printll(char: str, **kwargs) -> None:
    '''Print an empty line followed by print with provided input'''
    print()
    printl(char, **kwargs)

#### Data Management
def get_uuid():
    return uuid.uuid4()

def csv_json(data):
    res = []
    keys = []
    i = 0
    for i, rs in enumerate(data):
        if i == 0:
            keys = rs
            trace(f'keys: {keys}')
        else:
            row = {}
            for key, val in enumerate(rs):
                warning(f'{keys[key]}: {val}')
                row[keys[key]] = val
            res.append(row)
            trace('row:', row)
    return res

def find_between(char, left='(', right=')'):
    res = str(char)
    try:
        lIndex = res.index(left) + len(left)
        rIndex  =res.index(right, lIndex)
        # Return if exist
        return res[lIndex:rIndex]
    except Exception as err:
        return char
    
def format_aws_acc(acc):
    acc = str(acc)
    res = ''
    for i in range(0, len(acc), 4):
        chars = acc[i:i+4]
        res += chars if not res else '-'+chars
    return res

def sort_dict(myDict={}):
    myKeys = list(myDict.keys())
    myKeys.sort()
    res = {i: myDict[i] for i in myKeys}
    return res

#### Date, Time, Cache & Session    
def get_dt() -> str:
    return datetime.now().astimezone(tz=None).isoformat()

def get_dtutc() -> str:
    return datetime.now(timezone.utc).isoformat()

def iso8601Time() -> str:
    '''Returns ISO 8601 datetime string'''
    return datetime.now(timezone.utc).isoformat()

def get_tdelta(now_date, **kwargs: dict[str, int]) -> str:
    '''Returns isoformat timedelta of now_date and valid **kwargs for timedelta
    
    Params:
        days         (int): optional 
        seconds      (int): optional
        microseconds (int): optional
        milliseconds (int): optional
        minutes      (int): optional
        hours        (int): optional
        weeks        (int): optional
    '''
    days = kwargs.get('days', 0)
    seconds = kwargs.get('seconds', 0)
    microseconds = kwargs.get('microseconds', 0)
    milliseconds = kwargs.get('milliseconds', 0)
    minutes = kwargs.get('minutes', 0)
    hours = kwargs.get('hours', 0)
    weeks = kwargs.get('weeks', 0)

    try:
        new_date = datetime.fromisoformat(now_date) + timedelta(
            days=days,  # type: ignore
            seconds=seconds, # type: ignore
            microseconds=microseconds, # type: ignore
            milliseconds=milliseconds, # type: ignore
            minutes=minutes, # type: ignore
            hours=hours, # type: ignore
            weeks=weeks # type: ignore
            )
        return new_date.isoformat()
    except Exception as err:
        error('utils.get_tdelta', err)
        return now_date

def safe_sess_name(name, size=20):
    res = name
    size -= 1
    chars_filter = ' :~`!#$%^&*()_;:"\\|][}{<>?}'+"'"
    unsafe_chars = [*chars_filter]
    unsafe_chars.append('---')
    unsafe_chars.append('--')

    for c in unsafe_chars:
        res = res.replace(c, '-')
        trace(f'{rspace(name, 50)} :: sess: {res[0:size]}')
    return res[0:size]
    
def file_mtime(file):
    if os.path.isfile(file):
        return os.path.getmtime(file)
    warning('utils.file_mtime invalid path:', file)
    return None

def file_mtime_after(file, ts):
    if os.path.isfile(file):
        fts = os.path.getmtime(file)
        if fts > float(ts): return True
        if fts < float(ts): return False
    warning('utils.file_mtime_after invalid path:', file)
    return False

def file_mtime_before(file, ts):
    if os.path.isfile(file):
        fts = os.path.getmtime(file)
        if fts < float(ts): return True
        if fts > float(ts): return False
    warning('utils.file_mtime_before invalid path:', file)
    return False

def get_ts():
    return float(format(datetime.timestamp(datetime.now()), '.6f'))

def fmt_ts(ts, digits=6):
    return float(format(ts, f'.{digits}f'))

def rand(start=1, stop=1, step=1):
    ''' usage: rand(start) or rand((start, stop[, step])'''
    if stop == 1 and start != 1: stop = start   
    return random.randrange(start=start, stop=stop, step=step)

def took_ts(ts):
    return float(format(get_ts()-ts, '.6f'))

def took_ts_ms(ts):
    return float(format((get_ts()-ts)*1000, '.3f'))

def took_ts_hms(ts):
    return str(timedelta(seconds=get_ts()-ts))

def cache_file(cName):
    cPath = cur_dir()['Path']+'/__cache__'
    trace('utils.cache_file::cPath',cPath)
    mk_folder(cPath)
    CACHE_PATH = os.environ.get('CACHE_PATH', cPath)
    cFile = f'{CACHE_PATH}/__cache__{cName}.json'
    trace('utils.cache_file::cFile',cFile)
    return cFile

def get_cache(cName):
    cFile = cache_file(cName)
    trace('utils.get_cache::isFile(cFile)',isFile(cFile))

    try:
        with open(cFile) as file:
            cData = json.load(file)
        if get_ts() > float(cData['Expiration']):
            warning('cache expired!')
            return False
        trace(f'urtils.get_cache success. name: {cName}')
        return cData['Data']
    except Exception as err:
        error(f'utils.get_cache failed. name: {cName}, error:', err)
        return False

def set_cache(cName, cData, ttl=86400):
    res = False
    cFile = cache_file(cName)

    cExpire = get_ts() + ttl
    jData = {
        'Name': cName,
        'Created': datetime.now(),
        'Expires': datetime.now() + timedelta(seconds=int(ttl)),
        'Expiration': cExpire,
        'TTL': ttl,
        'Data': cData,
    }
    try:
        with open(cFile, 'w') as file:
            json.dump(jData, file, default=str, sort_keys=False)
        trace(f'urtils.set_cache success. name: {cName}')
        return True
    except Exception as err:
        error(f'urtils.set_cache failed. name: {cName}, error:', err)
        return False

def unset_cache(cName):
    cFile = cache_file(cName)
    if os.path.isfile(cFile):
        os.remove(cFile)
    return os.path.isfile(cFile)

def get_session(profile='default'):
    '''Returns boto3 session by profile name or 'default' profile if no profile requested'''
    try: 
        session = boto3.Session(profile_name=profile)
        return session
    except Exception as err:
        pass
    return 

def get_globals(sortit=True):
    iVars = globals()
    if sortit: iVars = sort_dict(iVars)
    return iVars

def types_report(iVars=[],sortit=True, echo=True):
    '''Returns variables & prints its info from iVars by lookup globals()'''
    res = []
    if sortit: iVars.sort()
    for i,var in enumerate(iVars):
        i += 1
        row = lspace(i, 5)
        tStr = find_between(type(globals()[var]), left="'", right="'")
        iVar = f"'{globals()[var]}'" if tStr == 'str' else globals()[var]
        if echo:
            print(f"{IND_SPC}{row}. {iColor(var,'iYellow')}: {iColor(type(globals()[var]), 'iGreen')} = {iColor(iVar,'iCyan')}")
        res.append({
            'Name': var,
            'Type': type(globals()[var]),
            'TypeString': tStr,
        })

    return res

#### Classes
class MyIndex():
    """Auto index based on defined index level starting from zero

    Usage:
        mi = MyIndex(3) # initialize 3 digits array [0, 0, 0]
    
        mi.set(0)       # returns 1         # increment digits[0]
        mi.set(1)       # returns 1.1       # increment digits[1]
        mi.set(1)       # returns 1.2       # increment digits[1]
        mi.set(2)       # returns 1.2.1     # increment digits[2]
        mi.set(2)       # returns 1.2.2     # increment digits[2]
        mi.set(1)       # returns 1.3       # increment digits[1]
        mi.set(2)       # returns 1.3.1     # increment digits[2]
        
        mi.get()        # returns [1, 3, 1] # return digits array

        # Tab
        mi = MyIndex(3, 2) # initialize 3 digits array [0, 0, 0] with tab size of 2

    """
    def __init__(self, digits=3, space=0, tab=0) -> None:
        self.cDigits = digits   # digits count
        self.space = space      # space size for all
        self.tab = tab          # tab size in space
        self.digits = []        # digits array
        trace(f'MyIndex.__init__({digits})')
        trace(f'{digits} Digits Index')
        for i in range(digits):
            self.digits.append(0)
            trace('i:', i, 'has', len(self.digits), 'digits')
        
    def get(self):
        """Returns current digits array"""
        return self.digits
    
    def set(self, i=0):
        """Returns incremented digits[i] item starting from 0
        
        Usage:
            MyIndex.set(0) Returns {n0+1}
            MyIndex.set(1) Returns {n0}.{n1+1}
            MyIndex.set(2) Returns {n0}.{n1}.{n2+1}
        """
        sTrace = True
        caller = getframeinfo(stack()[1][0])
        if caller.function not in log_functions():
            sTrace = False
        trace(f'MyIndex.set({i})')
        # Init 
        old = []
        for d in range(self.cDigits): old.append(self.digits[d])
        if i <= self.cDigits: 
            self.digits[i] += 1
        new = []
        for d in range(self.cDigits): new.append(self.digits[d])

        if isTrace() and sTrace:
            trace(f'MyIndex.set({i}) Old', old)
            trace(f'MyIndex.set({i}) New', new)

        # If there is gigits after self.digits[i-1] reset it to zero
        # example MyIndex.set(2) then MyIndex.set(1) then MyIndex.set(2) should be zero
        for d in reversed(range(self.cDigits)):
            if new[d] == old[d] and old[d] > 0 and d >= i : 
                trace('Reset Index', d, 'New', new[d], 'Old', old[d])
                new[d] = 0
                self.digits[d] = 0
                if isTrace() and sTrace:
                    trace('New', self.digits, 'Old', old, 'Reset')

        res = ''
        for d in range(self.cDigits):
            if isTrace() and sTrace:
                trace(f'MyIndex.set({i})', f'digits[{d}]:', self.digits[d], 'res', f"'{res}'")
            if self.digits[d] > 0:
                res = f'{res}.{self.digits[d]}' if res != '' else f'{self.digits[d]}'
                if isTrace() and sTrace:
                    trace(f'MyIndex.set({i})', f'digits[{d}]:', self.digits[d], 'res', f"'{res}'", 'outcome')
        if self.space > 0: res = ' '*self.space + res

        return res if self.tab == 0 else ' '*self.tab*(i+1) + res
    
class Timer:
    '''Timer class to register excution duration & print summary
    
    Usage:
        t = Timer()                 # Initialize Timer
        t.set('Start Script A')     # Register time since init    
        t.set('Start Script B')     # Register time since last register

        t.print_table()             # Print Timer data table
        took = t.took()             # Get Total Timer time
    '''
    def __init__(self):
        self.ts = 0
        self.events = []
        self.header = ['#', 'Event', 'Took', 'Total']
        self.table = []
        self.total = 0

    def get_ts(self):
        ts = datetime.timestamp(datetime.now()) # type: ignore
        if not self.ts:
            self.ts = ts
        return ts
    
    def iso8601Time(self) -> str:
        '''Returns ISO 8601 Time string'''
        return datetime.now(timezone.utc).isoformat() # type: ignore

    def localTime(self) -> str:
        '''Returns ISO 8601 Local Time string'''
        return datetime.now().astimezone(tz=None).isoformat() # type: ignore

    def set(self, char: str =''):
        ts = self.get_ts()
        utc = self.iso8601Time()
        local = self.localTime()
        row = len(self.events)+1
        if len(self.events) == 0:
            took = total = 0 
        else:
            took  = ts - self.events[-1]['TimeStamp']
            total = ts - self.events[0]['TimeStamp']
        self.events.append({
            '#': row,
            'Event': char, 
            'TimeStamp': ts,
            'Local': local,
            'UTC': utc,
            'Took': took,
            'Total': total
        })
        self.total = total
        self.table.append( [ row, char, took, total ] )

    def get_events(self):
        return self.events

    def get_table(self):
        return {
            'Header': self.header,
            'Table': self.table
        }

    def _rspace(self, string, width=3):
        return str(string) + ' '*(width-len(str(string))) if len(str(string)) < width else str(string)

    def _lspace(self, string, width=3):
        return  ' '*(width-len(str(string))) + str(string) if len(str(string)) < width else str(string)

    def _ndigits(self, string, width=3):
        return  '0'*(width-len(str(string))) + str(string) if len(str(string)) < width else str(string)

    def _fmt_ts(self, ts, digits=6):
        return float(format(ts, f'.{digits}f'))

    def event_process(self, digits=3):
        for i, event in enumerate(self.events):
            tPercent = event['Took']/self.total if self.total > 0 else 0
            self.events[i]['Percent'] = self._fmt_ts(tPercent*100, 2)

    def print_table(self, order=None, digits=3):
        '''Times are in ms, order=asc|desc'''

        # Get max len of Events
        maxEvent = 0
        for e in self.events:
            maxEvent = len(e['Event']) if len(e['Event']) > maxEvent else maxEvent
        maxEvent += 2

        # Get len Events Count
        lenCount = len(str(len(self.events)))
        lenCount += 2

        # Print Header
        tWidth = lenCount+12+12+8 
        if tWidth+maxEvent < 90: maxEvent = 80 - tWidth
        print(self._lspace('#', lenCount), end=' ')
        print(self._rspace('Event', maxEvent), end=' ')
        print(self._lspace('Took in ms', 12), end=' ') # len: 12+1+2 = 15 
        print(self._lspace('Total in ms', 12), end=' ') # len: 12+1+2 = 15
        print(self._lspace('Took%', 8))
        hLine = lenCount+maxEvent+3+15+15+9
        tLine = hLine-15-9-2-2
        print('-'*hLine)

        # Process Events
        self.event_process()
        
        if order and order.lower() == 'asc':
            self.events.sort(key=operator.itemgetter('Took'), reverse=True)

        if order and order.lower() == 'desc':
            self.events.sort(key=operator.itemgetter('Took'), reverse=False)

        # Print Events
        for i, event in enumerate(self.events):
            print(self._lspace(event['#'], lenCount), end=' ')
            # Convert to ms
            iTook = self._fmt_ts(event['Took']*1000, digits)
            iTotal = self._fmt_ts(event['Total']*1000, digits)
            print(self._rspace(event['Event'], maxEvent), end=' ')
            print(self._lspace('{:.3f}'.format(iTook), 12), end=' ') 
            print(self._lspace('{:.3f}'.format(iTotal), 12), end=' ')
            print(self._lspace('{:.2f}'.format(event['Percent']), 9)+'%')

        # Print Total
        print('-'*hLine)
        total = self._fmt_ts(self.total*1000, digits)
        print(self._lspace('Total in ms', tLine), self._lspace(total, 12)) 


    def took(self):
        return '%.3f' % self.total

class AST:
    '''Abstract Syntax Tree 
    Generates functions, classes, methods and their arguments for a given python filename

    Args:
        filename (str): Python filename

    Returns:
        None 
    '''
    def __init__(self, filename=os.path.basename(__file__)):
        self.filename = filename
        self.node = None
        self.data = {
            'Functions': [],
            'Classes': []
        }
        try:
            with open(filename) as file:
                self.node = ast.parse(file.read()) # type: ignore

            self.functions = [n for n in self.node.body if isinstance(n, ast.FunctionDef)] # type: ignore
            self.classes =   [n for n in self.node.body if isinstance(n, ast.ClassDef)] # type: ignore

            for function in self.functions:
                self.__info(function)

            for class_ in self.classes:
                methods_info = []
                methods = [n for n in class_.body if isinstance(n, ast.FunctionDef)] # type: ignore
                for method in methods:
                    methods_info.append(self.__info(method, isClass=True))
                self.data['Classes'].append({'Class': class_.name, 'Methods': methods_info}) # type: ignore
        except FileNotFoundError as err:
            print(f'FileNotFoundError: {err}')
        except Exception as err:
            print(f'UnexpectedError: {err}')

    def __info(self, functionNode, isClass = False):
        args = ([arg.arg for arg in functionNode.args.args])
        if not isClass:
            self.data['Functions'].append({functionNode.name: args})
        return {functionNode.name: args}

    def __print_func(self, data, isClass = False):
        num = 2 if isClass else 1
        i = 0
        for rs in data:
            i += 1
            iStr = lspace(i, 3)
            for func,args in rs.items():
                args_str = ', '.join(args)
                if len(args) > 0:
                    console.print(f"{IND_SPC*num}{iStr}. {rColor(func,'iYellow')}( {rColor(args_str,'iCyan')} )")
                else:
                    console.print(f"{IND_SPC*num}{iStr}. {rColor(func,'iYellow')}()")

        return

    def get_info(self):
        return self.data

    def print_info(self):
        fCount = len(self.data['Functions'])
        cCount = len(self.data['Classes'])
        printl(f'### {self.filename} Functions ({fCount})')
        self.__print_func(self.data['Functions'])
        printll(f'### {self.filename} Classes ({cCount})')
        for i,class_ in enumerate(self.data['Classes']): 
            if i > 0: print()
            i += 1
            iStr = lspace(i, 3)
            console.print(f"{IND_SPC}{iStr}. Class {rColor(class_['Class'],'iGreen')}")
            self.__print_func(class_['Methods'], isClass=True)

class DictErr:
    def __init__(self, aa, silent=True):
        if silent:
            printll('Dictionary Error Swallowing Anti-Pattern')
            printl('No error message at all')
        else:
            printll('Dictionary Error Hiding Anti-Pattern')
            printl('Error message but hides the location that caused the error')
        print('See: https://en.wikipedia.org/wiki/Error_hiding')
        print(f'dict          : {aa}')
        print(f'dict.keys()   : {aa.keys()}')
        print(f'dict.values() : {aa.values()}')
        print(f'dict.items()  : {aa.items()}')

        try:
            aa.dict = []
        except Exception as err:
            if not silent:
                print(f'1. {type(err).__name__}: {err}') # type: ignore

        try:
            aa.dict = {}
        except Exception as err:
            if not silent:
                print(f'2. {type(err).__name__}: {err}') # type: ignore


        tags = {'Tags': []}
        printll('Key/Value')
        for key,val in aa.items():
            dict = {'Name': key, 'Value': val}
            tags['Tags'].append(dict)
            print(f'{IND_SPC}{dict}')

        printll('Tags - Json')
        print(pjson(tags))

        printll('Tags - Yaml')
        print(pyaml(tags))

#### Demo Functions
def demo_alignment():
    aCount = MyIndex(2)
    aWidth = 50
    aMsgs = [
        'Sed etincidunt neque quaerat adipisci neque velit dolore.',
        'Neque ipsum non quisquam ipsum sed.',
    ]
    aRange = 5
    for i in range(aRange):
        aMsg = aMsgs[i] if i < len(aMsgs) else lorem.sentence() 
        aStat = triStateColor(f'{len(aMsg)}/{aWidth}', len(aMsg) <= aWidth)
        print(f" {aCount.set(0)}. Sentence is: '{aMsg}', Width: {aStat}, Max: {aWidth}")
        print(f"    {aCount.set(1)}. cspace: '{cspace(string=aMsg, width=aWidth, trunk=True)}'")
        print(f"    {aCount.set(1)}. lspace: '{lspace(string=aMsg, width=aWidth, trunk=True)}'")
        print(f"    {aCount.set(1)}. rspace: '{rspace(string=aMsg, width=aWidth, trunk=True)}'")

def demo_locals(sortit=True):
    var = row = iVars = iVar = isStr = None
    i = 0
    iVars = locals()
    if sortit: iVars = sort_dict(iVars)
    print(f"Local Variables for Function '{iColor(inspect.stack()[0][3], 'iYellow')}(sorted={sortit})'")
    for i,var in enumerate(iVars):
        i += 1
        row = lspace(i, 5)
        tStr = find_between(type(locals()[var]), left="'", right="'")
        iVar = f"'{locals()[var]}'" if tStr == 'str' else locals()[var]
        print(f"{IND_SPC}{row}. {iColor('Local', 'iBlue')}: {iColor(var,'iYellow')}: {iColor(type(locals()[var]), 'iGreen')} = {iColor(iVar,'iCyan')}")
    print(f"{iColor('Notice:', 'iYellow')} Each 'variable' 'type' and 'value' are valid for point in time of collecting the data, and they may change during execution.")

def demo_globals(sortit=True):
    var = row = iVars = iVar = isStr = None
    i = 0
    iVars = globals()
    if sortit: iVars = sort_dict(iVars)
    print(f"Global Variables for Environemt")
    for i,var in enumerate(iVars):
        i += 1
        row = lspace(i, 5)
        tStr = find_between(type(globals()[var]), left="'", right="'")
        iVar = f"'{globals()[var]}'" if tStr == 'str' else globals()[var]
        print(f"{IND_SPC}{row}. {iColor('Global', 'iCyan')}: {iColor(var,'iYellow')}: {iColor(type(globals()[var]), 'iGreen')} = {iColor(iVar,'iCyan')}")
    print(f"{iColor('Notice:', 'iYellow')} Each 'variable' 'type' and 'value' are valid for point in time of collecting the data, and they will change during execution.")

def demo_rich_color():
    console.rule("[bold red]Chapter 1")
    console.print(locals())
    aligns = [ 'left', 'center', 'right' ]
    align = aligns[0]
    types = [ 'blink', 'bold', 'italic', 'underline' ]
    for type in types:
        for i, color in enumerate(colors()):
            if color[0:1] != 'i':
                if i == 5 or i == 13: color = 'dodger_blue1'
            else:
                color = 'bright_'+color[1:]
            if 'Gray' in color: color = color.replace('Gray', 'Black')
            i += 1
            color = color.lower().strip()
            console.rule(f"[{type} {color}]Chapter {i} {type } {color.title()}" ,align=align) # type: ignore

    for c in range(0,255):
        if c == 4 or c == 12: c = 33
        console.print(f"{lspace(c,3)}. You can use style with value of any: color({c})", style=f'color({c})')

def demo_MyIndex(digits=4, space=2, tab=0):
    mi = MyIndex(digits, space, tab)
    print(f'{mi.set(0)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(2)}. {lorem.sentence()}')
    print(f'{mi.set(2)}. {lorem.sentence()}')
    print(f'{mi.set(0)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(0)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(2)}. {lorem.sentence()}')
    print(f'{mi.set(2)}. {lorem.sentence()}')
    print(f'{mi.set(0)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(1)}. {lorem.sentence()}')
    print(f'{mi.set(2)}. {lorem.sentence()}')
    print(f'{mi.set(3)}. {lorem.sentence()}')
    print(f'{mi.set(3)}. {lorem.sentence()}')

#### Get Arguments
def get_args(show_help = False):
    # https://docs.python.org/3/library/argparse.html
    file = cur_dir()['FileName']
    
    arg_desc = f'''\
Utility Functions & Classes
-------------------------------------------------------------------------------
Utilty to manage cache, color, date, files, folders, logs, 
    print, and time function with calsses for:
        - AST (Abstract Syntax Tree - List Functions, Classes & Methods)
        - MyIndex (Auto index based on defined index level starting from zero)
        - Timer (Timer class to register excution duration & print summary)
        - NoAliasDumper (Yaml safe dumper class)

default: skip is default for all options which start with --show
'''
    epilog = '''\
GitHub: https://github.com/FMI-Test/api
'''
    parser = argparse.ArgumentParser(formatter_class = argparse.RawDescriptionHelpFormatter,
                                     description= arg_desc,
                                     epilog = epilog)
    '''
    parser.add_argument('filename', type=str,                       # optional positional argument
                         help='Get filename')
    parser.add_argument('path', type=str, required=True,            # required positional argument
                         help='Get filename')
    parser.add_argument('-c', '--count' type=int,                   # option value
                         help='Get count') 
    parser.add_argument('-s', '--skip-vars', action='store_true',   # on/off flag
                         help='skip vars')
    '''

    parser.add_argument('-c', '--show-color', action='store_true', help='show colors range demo')
    parser.add_argument('-d', '--show-diff', action='store_true', help='show globals variables diff before & after demo')
    parser.add_argument('-g', '--show-global', action='store_true', help='show global env vars demo')
    parser.add_argument('-j', '--show-just', action='store_true', help='show text alignement demo')
    parser.add_argument('-l', '--show-local', action='store_true', help='show local env vars demo')
    parser.add_argument('-o', '--show-log', action='store_true', help='show log levels demo')
    parser.add_argument('-t', '--show-timer', action='store_true', help='show Timer Asc & Desc Demo')

    if show_help: parser.print_help()

    res = parser.parse_args()

    return vars(res)

if __name__ == '__main__':
    gVarsStart = get_globals()
    args = get_args()

    mi = MyIndex(digits=3)
    summary = []
    timer = Timer()

    UNITTEST = True
    rName = cur_file().title()
    summary.append(f'### Utilities Function / {rName}')
    ppwide(summary[-1])
    timer.set(rName)

    cur_level = LOGLEVEL
    cur_colored = COLORED
    COLORED = True
    if args.get('show_log'):
        for level in log_levels():
            LOGLEVEL = level
            bLevel = bTrace = bDebug = bInfo = bWarning = bError = bCritical = True
            bLevel    = LOGLEVEL
            bTrace    = LOGLEVEL in [ 'TRACE' ]
            bDebug    = LOGLEVEL in [ 'DEBUG', 'TRACE' ]
            bInfo     = LOGLEVEL in [ 'SUCCESS', 'INFO', 'DEBUG', 'TRACE' ]
            bWarning  = LOGLEVEL in [ 'WARN', 'WARNING', 'SUCCESS', 'INFO', 'DEBUG', 'TRACE' ]
            bError    = LOGLEVEL in [ 'ERROR', 'WARN', 'WARNING', 'SUCCESS', 'INFO', 'DEBUG', 'TRACE' ]
            bCritical = LOGLEVEL in [ 'CRITICAL', 'ERROR', 'WARN', 'WARNING', 'SUCCESS', 'INFO', 'DEBUG', 'TRACE' ]

            print()
            summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Log / {level}')
            ppwide(summary[-1])
            uColor = triStateColor('UNITTEST', UNITTEST)
            wColor = iColor(whichLog(), 'iYellow')
            dColor = triStateColor(f'isDebug():{isDebug()}', isDebug())
            tColor = triStateColor(f'isTrace():{isTrace()}', isTrace())
            print(f"{uColor}, {wColor}, {dColor}, {tColor}")
            trace(f'unittest')
            debug(f'unittest')
            info(f'unittest')
            success(f'unittest')
            warning(f'unittest')
            error(f'unittest')
            iAbort(f'unittest')
            sysExit(f'unittest')
        timer.set('Logs Demo')
        print()

    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Colors')
    ppwide(summary[-1])
    iVars = iColor("string, color, cStyle='NORMAL'",'iCyan')
    print(f"Demo of {iColor('iColor', 'iYellow')}( {iVars} )")
    def max_len(iVars=[]):
        res = 0
        for var in iVars:
            res = max([len(var), res])
        return res
    
    cIndex = MyIndex(digits=3, space=2)
    maxLen = max_len(colors())
    print(' '.ljust(3+1), 
          'Color'.ljust(maxLen), 
          ("cStyle='"+cStyles()[0]+"'").ljust(25), 
          ("cStyle='"+cStyles()[1]+"'").ljust(25), 
          ("cStyle='"+cStyles()[2]+"'").ljust(25)
          )
    print('-'*90)
    for i, color in enumerate(colors()):
        i += 1
        iStr = lspace(i, 3)
        print(
            f'{iStr}. {color.ljust(maxLen)}', 
            iColor(f'This is {cStyles()[0]} {color}'.ljust(25), color, cStyles()[0]), 
            iColor(f'This is {cStyles()[1]} {color}'.ljust(25), color, cStyles()[1]), 
            iColor(f'This is {cStyles()[2]} {color}', color, cStyles()[2])
        )
    timer.set('Colors Demo')

    print()
    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / cur_dir()')
    ppwide(summary[-1])
    ppjson(cur_dir())
    file = cur_dir()['File']

    LOGLEVEL = cur_level
    print()
    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / AST')
    ppwide(summary[-1])
    ast = AST(file)
    ast.print_info()
    timer.set('AST Demo - Abstract Syntax Tree')

    td = 'days=5 )'
    spc = 13
    sspace = len('get_tdelta(')*' '
    print()
    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Date & Time')
    ppwide(summary[-1])
    print(sspace, iColor(lspace('get_dt()', len(td)+spc+2),'iYellow'), ':', get_dt() )
    print(sspace, iColor(lspace('get_dtutc()', len(td)+spc+2),'iYellow'), ':', get_dtutc() )
    print(sspace, iColor(lspace('iso8601Time()', len(td)+spc+2),'iYellow'), ':', iso8601Time() )
    timer.set('Demo Date & Time')

    print()
    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Time Delta')
    ppwide(summary[-1])
    msg = 'get_dt()'
    try:
        now_date = get_dt()
        new_date = get_tdelta(now_date, days=5) # type: ignore
        print('get_tdelta(', lspace(msg, spc)+',', td, ':', new_date)
    except Exception as err:
        print(msg, 'error:', err)
    
    msg = 'get_dtutc()'   
    try:
        now_date = get_dtutc()
        new_date = get_tdelta(now_date, days=5) # type: ignore
        print('get_tdelta(', lspace(msg, spc)+',', td, ':', new_date)
    except Exception as err:
        print(msg, 'error:', err)
    
    msg = 'iso8601Time()'
    try:
        now_date = iso8601Time()
        new_date = get_tdelta(now_date, days=5) # type: ignore
        print('get_tdelta(', lspace(msg, spc)+',', td, ':', new_date)
    except Exception as err:
        print(msg, 'error:', err)
    timer.set('Demo Time Delta')

    print()
    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Rich Color')
    ppwide(summary[-1])

    if args.get('show_color'):
        demo_rich_color()
        timer.set('Demo Rich Colors')

    for color in colors():
        console.print(rColor(f'You can use style with value of many colors like {color}', color))
    timer.set('Demo Rich Color')

    if args.get('show_local'):
        print()
        summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Local Variables ')
        ppwide(summary[-1])
        demo_locals()
        timer.set('Demo Local Env Vars')

    if args.get('show_global'):
        print()
        summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Global Variables ({len(globals())})')
        ppwide(summary[-1])
        demo_globals()
        timer.set('Demo Global Env Vars')

    print()
    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Virtual Environment')
    ppwide(summary[-1])
    print('Is venv activated?   ', isVenv())
    print('Is local environment?', isLocal())
    timer.set('Demo Virtual Environment')

    print()
    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / MyIndex 4 Levels & Tab 2 Demo')
    ppwide(summary[-1])
    demo_MyIndex(digits=4, space=2, tab=2)
    timer.set('Demo MyIndex 4 Levels Demo')

    # Text Alignment Demo
    if args.get('show_just'):
        print()
        summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Text Alignment Demo')
        ppwide(summary[-1])
        demo_alignment()
        timer.set('Demo Text Alignment')

    print()
    summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Timer Demo - Chronological')
    ppwide(summary[-1])
    # Prevent output print
    buffer = StringIO()
    sys.stdout = buffer
    timer.print_table()
    # skipped_print = buffer.getvalue() # store skipped print
    # Restore output print
    sys.stdout = sys.__stdout__
    timer.set('Demo Timer')
    timer.print_table()

    if args.get('show_timer'):
        print()
        summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Timer Demo - Took Asending')
        ppwide(summary[-1])
        timer.print_table('asc')

        print()
        summary.append(f'### {mi.set(0)}. Utilities Function / {rName} / Timer Demo - Took Descending')
        ppwide(summary[-1])
        timer.print_table('desc')
    
    # Demo Summary
    print()
    for i,s in enumerate(summary):
        if i == 0: 
            ppwide(s)
        else:
            print(s.replace('### ','    '))

    print()
    ppwide(f'### Utilities Function / {rName} / Terminal size')
    tSize = os.get_terminal_size()
    print('Terminal Lines:', tSize.lines)
    print('Terminal Width:', tSize.columns)

    if args.get('show_diff'):
        gVarsEnd = get_globals()
        print()
        ppwide(f'### Utilities Function / {rName} / Had {len(gVarsStart)} Global Vars, Now Has {len(gVarsEnd)}')
        gDiff = []
        for var in gVarsEnd.keys():
            if var not in gVarsStart and var != 'gVarsStart':
                gDiff.append(var)
        gDiffDetail = types_report(gDiff, sortit=True, echo=True)
    
    # https://docs.python.org/3/library/textwrap.html
    ppwide(f'### Utilities Function / {rName} / textwrap')

    pLink = 'https://docs.python.org/3/library/textwrap.html'
    pText = 'The textwrap module provides some convenience functions, as well as TextWrapper, the class that does all the work. If you’re just wrapping or filling one or two text strings, the convenience functions should be good enough; otherwise, you should use an instance of TextWrapper for efficiency.'
    pWidth = TO_LEN 
    
    pArr = textwrap.fill(pText, width=pWidth)
    print(pArr)

    print()
    print(textwrap.fill(pText, width=pWidth, subsequent_indent='  '))

    print()
    print(textwrap.shorten(pText, width=pWidth))

    iText = []
    for i in range(10):
        iText.append(lorem.sentence())

    dLen = 60
    dText = f"""
        This is left indeneted text like help in -h argparser
        {to_len('-', rep = '-', to_len=dLen)}

        This is {rName} Demo for textwrap.dedent
        {to_len('=', rep = '=', to_len=dLen)}
            1. {textwrap.shorten(iText[0], dLen-8)}
            2. {textwrap.shorten(iText[2], dLen-8)}
            3. {textwrap.shorten(iText[3], dLen-8)}
            4. {textwrap.shorten(iText[4], dLen-8)}
            5. {textwrap.shorten(iText[5], dLen-8)}
            6. {textwrap.shorten(iText[6], dLen-8)}
            7. {textwrap.shorten(iText[7], dLen-8)}
            8. {textwrap.shorten(iText[8], dLen-8)}
            9. {textwrap.shorten(iText[9], dLen-8)}
    """
    print()
    print(textwrap.dedent(dText))

    print()
    print(pLink)    

    print()
    ppwide(f'### Utilities Function / {rName} / Toml Config')
    ppjson(CFG_UTILS)



    print()
    ppwide(f'### Utilities Function / {rName} / Help')
    get_args(show_help=True)

    
    '''
    243 gray
    227 yellow
    196 red 

❌ cross_mark                                            
❎ cross_mark_button  
❗ exclamation  
⛔ no_entry     
❓ question                                              
✅ white_check_mark




'''
