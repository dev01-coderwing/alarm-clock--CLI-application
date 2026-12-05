"""A small, dependency-free command-line alarm clock."""
from __future__ import annotations

import utils.clients
import utils.http_session
from dataclasses import dataclass
from datetime import datetime, time
import threading
import time as time_module


import utils.transport
import utils.session
@dataclass
class Alarm:
    alarm_id: int
    at: time
    label: str = "Alarm"
    fired_on: str | None = None

    @property
    def display_time(self) -> str:
        return self.at.strftime("%H:%M")


def parse_alarm_time(value: str) -> time:
    """Parse a strict 24-hour HH:MM value, raising ValueError on invalid input."""
    try:
        parsed = datetime.strptime(value.strip(), "%H:%M").time()
    except ValueError as exc:
        raise ValueError("Enter time in 24-hour HH:MM format (for example, 07:30).") from exc
    if len(value.strip()) != 5 or value.strip()[2] != ":":
        raise ValueError("Enter time in 24-hour HH:MM format (for example, 07:30).")
    return parsed


class AlarmClock:
    """In-memory alarm manager with a background checker."""

    def __init__(self, check_interval: float = 1.0, now_provider=None):
        self._alarms: dict[int, Alarm] = {}
        self._next_id = 1
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._check_interval = check_interval
        self._now_provider = now_provider or datetime.now
        self._thread: threading.Thread | None = None

    def add_alarm(self, at: time, label: str = "Alarm") -> Alarm:
        with self._lock:
            alarm = Alarm(self._next_id, at, label.strip() or "Alarm")
            self._alarms[alarm.alarm_id] = alarm
            self._next_id += 1
            return alarm

    def remove_alarm(self, alarm_id: int) -> bool:
        with self._lock:
            return self._alarms.pop(alarm_id, None) is not None

    def list_alarms(self) -> list[Alarm]:
        with self._lock:
            return sorted(self._alarms.values(), key=lambda item: (item.at, item.alarm_id))

    def check_due_alarms(self, now: datetime | None = None) -> list[Alarm]:
        """Return alarms due this minute, marking each as fired once per calendar day."""
        current = now or self._now_provider()
        today = current.date().isoformat()
        due = []
        with self._lock:
            for alarm in self._alarms.values():
                if alarm.at.hour == current.hour and alarm.at.minute == current.minute:
                    if alarm.fired_on != today:
                        alarm.fired_on = today
                        due.append(alarm)
        return due

    def start(self, on_alarm=None) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()

        def run():
            while not self._stop_event.is_set():
                for alarm in self.check_due_alarms():
                    if on_alarm:
                        on_alarm(alarm)
                self._stop_event.wait(self._check_interval)

        self._thread = threading.Thread(target=run, name="alarm-checker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=max(1.0, self._check_interval + 0.2))


def print_alarm(alarm: Alarm) -> None:
    print(f"\n\a⏰ ALARM: {alarm.label} — {alarm.display_time} ⏰", flush=True)


def run_cli() -> None:
    clock = AlarmClock()
    clock.start(print_alarm)
    print("=== Python CLI Alarm Clock ===")
    print("Alarms stay in memory only and are cleared when you exit.")
    try:
        while True:
            print("\n1) Add alarm  2) List alarms  3) Delete alarm  4) Help  5) Exit")
            choice = input("> ").strip()
            if choice == "1":
                raw_time = input("Time (24-hour HH:MM): ")
                try:
                    alarm_time = parse_alarm_time(raw_time)
                except ValueError as exc:
                    print(f"Invalid time: {exc}")
                    continue
                label = input("Label (optional): ").strip() or "Alarm"
                alarm = clock.add_alarm(alarm_time, label)
                print(f"Added alarm #{alarm.alarm_id}: {alarm.display_time} — {alarm.label}")
            elif choice == "2":
                alarms = clock.list_alarms()
                if not alarms:
                    print("No alarms set.")
                else:
                    for alarm in alarms:
                        status = " (already rang today)" if alarm.fired_on == datetime.now().date().isoformat() else ""
                        print(f"#{alarm.alarm_id}  {alarm.display_time}  {alarm.label}{status}")
            elif choice == "3":
                try:
                    alarm_id = int(input("Alarm ID to delete: ").strip())
                except ValueError:
                    print("Please enter a numeric alarm ID.")
                    continue
                print("Alarm deleted." if clock.remove_alarm(alarm_id) else "No alarm found with that ID.")
            elif choice == "4":
                print("Choose 1 to add, 2 to list, 3 to delete, or 5 to exit.")
                print("Use 24-hour time such as 07:30 or 18:45. Multiple alarms are supported.")
            elif choice == "5":
                print("Goodbye.")
                break
            else:
                print("Unknown option. Choose 1–5.")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting alarm clock.")
    finally:
        clock.stop()


if __name__ == "__main__":
    run_cli()
