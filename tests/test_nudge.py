from datetime import datetime, timedelta, timezone
import unittest

from seneca_desktop.nudge import NudgeEngine
from seneca_desktop.school_core import manual_class
from seneca_desktop.workspace_core import Workspace


class NudgeWeekTest(unittest.TestCase):
    def setUp(self):
        self.monday = datetime(2026, 11, 16, 16, tzinfo=timezone.utc).astimezone()
        self.work = Workspace({})
        subject = self.work.add_subject('Calculus')
        self.work.data['school_classes'] = [
            manual_class('Calculus', subject['id'], 0, '18:00', '19:00',
                         '2026-11-16', '2026-11-22')
        ]
        meeting = self.work.data['school_classes'][0]['meetings'][0]
        self.starts = datetime.fromisoformat(meeting['start']).astimezone()
        self.work.add_task('Worksheet', (self.starts + timedelta(hours=2)).isoformat(), 40)
        self.work.add_task('Reading', (self.starts + timedelta(hours=3)).isoformat(), 40)

    def test_class_ranks_first_and_meetings_always_suppress(self):
        engine = NudgeEngine()
        self.assertEqual(engine.choose(self.work, self.starts-timedelta(minutes=10)).target, 'calendar')
        for minute in range(60):
            self.assertIsNone(engine.choose(self.work, self.starts+timedelta(minutes=minute)))
        self.assertEqual(engine.choose(self.work, self.starts+timedelta(hours=1)).target, 'assignment')

    def test_snooze_and_two_consecutive_dismissals_survive_restart(self):
        now = self.starts-timedelta(minutes=5)
        engine = NudgeEngine()
        engine.choose(self.work, now)
        engine.respond(now, dismiss=True)
        engine = NudgeEngine(engine.state)
        self.assertIsNone(engine.choose(self.work, now+timedelta(minutes=25)))
        after_class = self.starts+timedelta(hours=1)
        self.assertEqual(engine.choose(self.work, after_class).target, 'assignment')
        engine.respond(after_class, dismiss=True)
        self.work.add_task('Thursday lab', (now+timedelta(days=2)).isoformat(), 30)
        self.assertIsNone(engine.choose(self.work, after_class+timedelta(hours=2)))
        self.assertEqual(engine.choose(self.work, now+timedelta(days=1)).target, 'assignment')

    def test_daily_budget_and_quiet(self):
        engine = NudgeEngine()
        now = self.starts-timedelta(minutes=5)
        self.assertIsNone(engine.choose(self.work, now, quiet=True))
        choices = []
        for _ in range(3):
            first = engine.choose(self.work, now)
            self.assertEqual(engine.choose(self.work, now), first)
            choices.append(first.target)
            engine.respond(now)
        self.assertEqual(choices, ['calendar', 'assignment', 'assignment'])
        self.assertIsNone(engine.choose(self.work, now))
