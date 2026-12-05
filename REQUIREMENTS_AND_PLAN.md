# Requirements, Design, and Implementation Plan

## Problem statement
Build a useful alarm clock as a Python CLI in a short build exercise. The program must stay terminal-only, require no database, and be easy to run and test.

## Refined requirements

### Functional
1. Add an alarm using strict 24-hour `HH:MM` input.
2. Support multiple alarms, optional labels, listing in chronological order, and deletion by ID.
3. Check for due alarms in the background while the user can still use the menu.
4. Notify using a terminal bell request and a readable message.
5. Prevent duplicate ringing for the same alarm on the same calendar day.
6. Exit cleanly with the menu option, Ctrl+C, or EOF.

### Quality / constraints
- Python standard library only; no web UI, React, or database.
- Invalid values must produce helpful errors rather than crash the app.
- Scheduling logic should be separated from CLI input/output.
- Core behavior must be testable without waiting for real clock time.
- Document setup, scope, design choices, limitations, and manual checks.

## Assumptions and edge-case decisions
- Times use the computer's local time and 24-hour format.
- An alarm created after its scheduled minute does not ring immediately; it rings at that time on the next day.
- Alarms are in memory and disappear on exit. This is an explicit trade-off to keep the exercise small and avoid persistence.
- The alarm checker polls once per second. Since alarms are minute-based, sub-second accuracy is unnecessary.
- Terminal bell playback depends on terminal and OS settings; a visible message is always printed.
- Snooze, selected weekdays, time zones, persistence, and multiple sound choices are out of scope.

## Design
- `parse_alarm_time`: strict input parsing and validation.
- `Alarm`: data object with ID, target time, label, and last-fired date.
- `AlarmClock`: thread-safe in-memory manager with add/list/remove/check operations.
- Background daemon thread: polls for due alarms and invokes a callback.
- `run_cli`: menu and user interaction only.
- `test_alarm_clock.py`: deterministic unit tests for parsing, CRUD behavior, and trigger timing.

A lock protects shared alarm state because the CLI thread mutates alarms while the scheduler thread checks them. An injectable time provider makes scheduler logic testable without real waiting.

## Implementation sequence (30-minute budget)
1. 0–4 min: clarify requirements, assumptions, and scope.
2. 4–8 min: choose module boundaries and concurrency approach.
3. 8–18 min: implement parser, alarm manager, scheduler, and menu.
4. 18–24 min: add automated tests for valid/invalid input and scheduling behavior.
5. 24–28 min: run tests, inspect edge cases, fix issues.
6. 28–30 min: document setup, limitations, and demo steps.

## Validation performed
Run:

```bash
python -m unittest -v
python -m py_compile alarm_clock.py
```

The unit suite covers valid and invalid time values, sorted listing, deletion behavior, once-per-day firing, and avoiding firing in the wrong minute.

## Review notes / remaining limitations
- This is a focused exercise implementation, not an OS service. The process must remain open.
- A terminal bell may be muted by the user's environment.
- The current unit tests cover the core logic; a short manual run is still recommended to verify the menu and terminal behavior on the target machine.
