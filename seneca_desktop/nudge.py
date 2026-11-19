"""Rank at most one local suggestion, with a persisted per-day delivery budget."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from .daily_core import review_queue
from .school_core import meetings, free_slots


@dataclass(frozen=True)
class Suggestion:
    key: str
    context: str
    action: str
    target: str


class NudgeEngine:
    def __init__(self, saved=None):
        self.state = dict(saved) if isinstance(saved, dict) else {}

    def roll(self, now):
        day = now.date().isoformat()
        if self.state.get('day') != day:
            self.state = {'day': day, 'shown': [], 'dismissals': 0}

    def choose(self, workspace, now, *, quiet=False, reminders=True):
        self.roll(now)
        data = workspace.data
        nearby = meetings(data, now, now + timedelta(minutes=10, seconds=1))
        if quiet or any(item['start'] <= now < item['end'] for item in nearby):
            self.state.pop('active', None)
            return None
        shown = self.state.get('shown', [])
        if not isinstance(shown, list):
            shown = []
        if self.state.get('dismissals') in (2, 3) or now.timestamp() < self.state.get('snooze_until', 0):
            return None
        choices = []
        for event in nearby:
            if now < event['start'] <= now + timedelta(minutes=10):
                minutes = max(1, int((event['start'] - now).total_seconds() / 60 + .999))
                choices.append(Suggestion(event['class'] + event['start'].isoformat(),
                                          f"{event['name']} starts in {minutes} min.", 'Open Calendar', 'calendar'))
        if reminders:
            deadlines = []
            for task in data['tasks']:
                if task.get('done') or task.get('deadline_cancelled') or not task.get('remind', True):
                    continue
                due = datetime.fromisoformat(task['due'])
                if now <= due <= now + timedelta(hours=24):
                    deadlines.append((due, task))
            for due, task in sorted(deadlines, key=lambda item: item[0]):
                choices.append(Suggestion(task['id'], f"{task['name']} is due {due.astimezone(now.tzinfo):%a %I:%M %p}.",
                                          'Open assignment', 'assignment'))
        if any(not row['new'] for row in review_queue(data, now)):
            choices.append(Suggestion('review', 'You have cards due for review.', 'Start review', 'review'))
        gap = now + timedelta(minutes=5)
        reserved = any(not block.get('done') and datetime.fromisoformat(block['start']) < now + timedelta(minutes=30)
                       and datetime.fromisoformat(block['end']) > now for block in data.get('school_blocks', []))
        if (not reserved and workspace.daily_plan(25)
                and any(start <= gap and end - start >= timedelta(minutes=25)
                        for start, end in free_slots(data, now, days=1))):
            choices.append(Suggestion('gap', 'You have time for a 25-minute study block.', 'Start study block', 'focus'))
        active = self.state.get('active')
        current = next((item for item in choices if item.key == active), None)
        if current:
            return current
        self.state.pop('active', None)
        if len(shown) >= 3:
            return None
        suggestion = next((item for item in choices if item.key not in shown), None)
        if suggestion:
            self.state['shown'] = shown + [suggestion.key]
            self.state['active'] = suggestion.key
        return suggestion

    def respond(self, now, dismiss=False):
        self.roll(now)
        if self.state.pop('active', None) is None:
            return
        if dismiss:
            self.state['dismissals'] = self.state.get('dismissals', 0) + 1
            self.state['snooze_until'] = (now + timedelta(hours=1)).timestamp()
        else:
            self.state['dismissals'] = 0
