#!/usr/bin/env python3
"""log-colorizer: Colorize and format log files in terminal. Supports JSON, syslog, Apache, and custom formats."""

import re, sys, json
from datetime import datetime

COLORS = {
    'ERROR': '\033[91m', 'WARN': '\033[93m', 'INFO': '\033[92m', 'DEBUG': '\033[94m',
    'TRACE': '\033[90m', 'FATAL': '\033[101m', 'reset': '\033[0m', 'bold': '\033[1m',
    'dim': '\033[2m', 'timestamp': '\033[36m', 'file': '\033[95m',
}

LEVELS = ['TRACE', 'DEBUG', 'INFO', 'WARN', 'ERROR', 'FATAL']
LEVEL_PATTERN = re.compile(r'\b(' + '|'.join(LEVELS) + r')\b', re.IGNORECASE)
TIMESTAMP_PATTERN = re.compile(r'\d{4}[-/]\d{2}[-/]\d{2}[T ]\d{2}:\d{2}:\d{2}')
IP_PATTERN = re.compile(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')

def colorize_line(line, json_mode=False, show_timestamp=False, filter_level=None):
    if filter_level:
        target = filter_level.upper()
        idx = LEVELS.index(target) if target in LEVELS else -1
        found = LEVEL_PATTERN.findall(line.upper())
        if not found: return None
        max_idx = max((LEVELS.index(l) for l in found if l in LEVELS), default=-1)
        if max_idx < idx: return None

    if json_mode:
        try:
            obj = json.loads(line.strip())
            line = json.dumps(obj, indent=2, ensure_ascii=False)
        except: pass

    if show_timestamp:
        now = datetime.now().strftime('%H:%M:%S')
        line = f'{COLORS["timestamp"]}[{now}]{COLORS["reset"]} {line}'

    # Colorize levels
    line = LEVEL_PATTERN.sub(lambda m: f'{COLORS.get(m.group(1).upper(), "")}{m.group(1)}{COLORS["reset"]}', line)
    # Dim timestamps
    line = TIMESTAMP_PATTERN.sub(lambda m: f'{COLORS["dim"]}{m.group(0)}{COLORS["reset"]}', line)
    return line

def tail_f(path, json_mode=False, filter_level=None):
    import time
    with open(path) as f:
        f.seek(0, 2)
        while True:
            line = f.readline()
            if line:
                colored = colorize_line(line.rstrip(), json_mode, filter_level=filter_level)
                if colored: print(colored)
            else: time.sleep(0.1)

def main():
    import argparse
    p = argparse.ArgumentParser(description='Colorize and filter log files')
    p.add_argument('files', nargs='*', help='Log files to process')
    p.add_argument('--json', action='store_true', help='Pretty-print JSON log lines')
    p.add_argument('--filter', '-f', choices=[l.lower() for l in LEVELS], help='Minimum log level')
    p.add_argument('--timestamp', '-t', action='store_true', help='Prepend timestamps')
    p.add_argument('--follow', action='store_true', help='Follow file like tail -f')
    args = p.parse_args()

    fl = args.filter.upper() if args.filter else None

    if not args.files:
        for line in sys.stdin:
            colored = colorize_line(line.rstrip(), args.json, args.timestamp, fl)
            if colored: print(colored)
        return

    for path in args.files:
        if args.follow:
            tail_f(path, args.json, fl)
        else:
            with open(path) as f:
                for line in f:
                    colored = colorize_line(line.rstrip(), args.json, args.timestamp, fl)
                    if colored: print(colored)

if __name__ == '__main__': main()
