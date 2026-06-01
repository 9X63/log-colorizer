# Log Colorizer

Colorize, filter, and tail log files in terminal. Zero dependencies.

## Features
- Auto-colorize log levels (ERROR=red, WARN=yellow, INFO=green, DEBUG=blue)
- Filter by minimum log level
- Pretty-print JSON log lines
- Follow mode (`--follow` for tail -f behavior)
- Piped input support

## Quick Start
```bash
python log_colorizer.py examples/app.log
python log_colorizer.py examples/app.log --filter warn
tail -f app.log | python log_colorizer.py
```

## Use Cases
- Devops: monitor production logs with color-coded severity
- Debugging: filter noise and focus on errors
- CI/CD: review build logs with clear visual hierarchy
