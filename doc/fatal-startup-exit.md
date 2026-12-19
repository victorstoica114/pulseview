# Exit status after a caught startup exception

With `ENABLE_STACKTRACE=OFF`, a fatal `std::exception` caught by `main()`
must return status 1. Previously the exception was logged, but a failure
before the event loop could leave the initial return status at 0.

For example, `--dont-scan --driver=demo:logic_channels=not-a-number --version`
fails while parsing a numeric scan option. Scripts must receive failure,
even though the diagnostic is still printed. The catch now sets the return
status and continues through the existing decoder and logging cleanup.
Successful version/help commands retain status 0.

`python3 contrib/check-startup-exit.py /path/to/pulseview` checks the real
executable with invalid, out of range and valid integers, plus help. It uses
only Demo startup, disables automatic scanning and never starts acquisition.
The unmodified executable fails both error-status checks. Use a build with
`ENABLE_STACKTRACE=OFF` and the matching runtime libraries.

PulseView can write preferences during startup, including `--version`.
Run in isolated settings (XDG directories on Linux), or save and restore
the account's PulseView registry settings on Windows. The check does not
perform that restoration itself.

This change covers the existing exception handler. Initialization errors
outside it and builds with stack traces enabled are separate paths.
