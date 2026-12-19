#!/usr/bin/env python3
"""Check real process exit codes using Demo startup only, without acquisition.

Run against a build with ENABLE_STACKTRACE=OFF. The application can update its
normal settings even with --version; use an isolated test account/settings or
save and restore them before running this check.
"""
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    if len(sys.argv) != 2:
        print('Usage: check-startup-exit.py /path/to/pulseview', file=sys.stderr)
        return 2
    executable = str(Path(sys.argv[1]).resolve())
    env = os.environ.copy()
    env['QT_QPA_PLATFORM'] = 'offscreen'
    common = ['--dont-scan', '--clean', '--version']
    cases = [
        ('invalid integer', common + ['--driver=demo:logic_channels=not-a-number'], 1, True),
        ('out of range integer', common + ['--driver=demo:logic_channels=999999999999999999999999'], 1, True),
        ('valid integer', common + ['--driver=demo:logic_channels=8'], 0, False),
        ('help', ['--dont-scan', '--help'], 0, False),
    ]
    results = []
    for name, arguments, expected, exception in cases:
        try:
            process = subprocess.run([executable, *arguments], env=env,
                                     capture_output=True, text=True, timeout=30)
            output = process.stdout + process.stderr
            passed = (process.returncode == expected and
                      ('Exception:' in output) == exception)
            if name == 'valid integer':
                passed = passed and 'PulseView' in output
            if name == 'help':
                passed = passed and 'Usage:' in output
            results.append(dict(name=name, arguments=arguments, passed=passed,
                                exit=process.returncode, expected=expected,
                                stdout=process.stdout, stderr=process.stderr))
        except (OSError, subprocess.TimeoutExpired) as error:
            results.append(dict(name=name, passed=False, error=str(error)))
    print(json.dumps(results, indent=2))
    return 0 if all(row['passed'] for row in results) else 1


if __name__ == '__main__':
    sys.exit(main())
