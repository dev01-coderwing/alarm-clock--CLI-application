# Python CLI Alarm Clock

A small command-line alarm clock built with Python's standard library only. No web UI, database, or third-party dependencies.

## Features

- Add multiple alarms using strict 24-hour `HH:MM` input.
- Give alarms optional labels.
- List alarms in time order and delete alarms by ID.
- A background thread checks the clock while the interactive menu is open.
- Alarms ring with a terminal bell and a clear message.
- Each alarm fires at most once per calendar day.
- Input validation and graceful exit on Ctrl+C / EOF.
- Automated unit tests for parsing, alarm management, and trigger behavior.

## Requirements

- Python 3.10+ (uses built-in type syntax).

## Run

```bash
python alarm_clock.py
```

Choose `1` to add an alarm, enter a time such as `07:30`, then optionally add a label. Leave the program running for the alarm to trigger. The process uses the computer's local system time.

## Test

```bash
python -m unittest -v
```

## Design decisions and trade-offs

- **In-memory only:** alarms are intentionally not persisted because the exercise prohibits a database and emphasizes a small CLI build. Exiting clears the alarms.
- **Standard library only:** reduces setup friction and avoids dependency installation during a short build exercise.
- **Background checker:** allows the menu to remain interactive while the scheduler checks for due alarms.
- **Once-per-day behavior:** prevents repeated ringing during the same minute. If the app is started after an alarm's scheduled minute, that alarm waits until the next day rather than firing late.
- **Time resolution:** checks once per second by default; the alarm is minute-based, so exact sub-second scheduling is unnecessary.
- **Sound:** `\a` requests a terminal bell. Whether an audible sound plays depends on the terminal and operating-system settings.

## Scope / limitations

- Alarms are lost when the application exits.
- The application must remain running to trigger alarms.
- Snooze, recurring-day selection, time zones, and persistent storage are intentionally out of scope for this 30-minute exercise.

## Suggested manual test checklist

1. Add `23:59` and verify it appears in the list.
2. Add `07:30` and verify alarms are sorted by time.
3. Try `7:30`, `24:00`, and `12:60`; each should be rejected.
4. Delete an existing alarm and then try deleting the same ID again.
5. Set an alarm one minute ahead and leave the app running until it rings.
6. Press Ctrl+C and verify the app exits cleanly.
7. Run `python -m unittest -v` and confirm all tests pass.

## Build notes

The implementation was designed around a small set of explicit behaviors, with alarm parsing and scheduling logic separated from the interactive CLI. The scheduler accepts an injectable clock (`now_provider`) so trigger logic can be tested deterministically without waiting for real time.
