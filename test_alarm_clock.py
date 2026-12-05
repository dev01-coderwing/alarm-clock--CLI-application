import unittest
from datetime import datetime, time

from alarm_clock import AlarmClock, parse_alarm_time


class ParseAlarmTimeTests(unittest.TestCase):
    def test_parses_valid_24_hour_times(self):
        self.assertEqual(parse_alarm_time("07:30"), time(7, 30))
        self.assertEqual(parse_alarm_time("23:59"), time(23, 59))
        self.assertEqual(parse_alarm_time("00:00"), time(0, 0))

    def test_rejects_invalid_times(self):
        for value in ("7:30", "24:00", "12:60", "abc", "", "12:30:00"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_alarm_time(value)


class AlarmClockTests(unittest.TestCase):
    def test_add_list_and_remove(self):
        clock = AlarmClock()
        late = clock.add_alarm(time(18, 30), "Evening")
        early = clock.add_alarm(time(7, 15), "Morning")
        self.assertEqual([a.alarm_id for a in clock.list_alarms()],
                         [early.alarm_id, late.alarm_id])
        self.assertTrue(clock.remove_alarm(late.alarm_id))
        self.assertFalse(clock.remove_alarm(late.alarm_id))
        self.assertEqual([early], clock.list_alarms())

    def test_alarm_fires_once_per_day(self):
        clock = AlarmClock()
        alarm = clock.add_alarm(time(7, 30), "Wake up")
        now = datetime(2026, 12, 5, 7, 30, 0)
        self.assertEqual(clock.check_due_alarms(now), [alarm])
        self.assertEqual(clock.check_due_alarms(now), [])
        next_day = datetime(2026, 12, 6, 7, 30, 0)
        self.assertEqual(clock.check_due_alarms(next_day), [alarm])

    def test_alarm_does_not_fire_at_wrong_minute(self):
        clock = AlarmClock()
        clock.add_alarm(time(7, 30))
        self.assertEqual(clock.check_due_alarms(datetime(2026, 12, 5, 7, 29)), [])


if __name__ == "__main__":
    unittest.main()
