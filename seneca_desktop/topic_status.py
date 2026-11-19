"""Class topic evidence from practice, not a points balance."""


def topic_status(data, identity):
    attempts = [row for row in data.get('attempts', []) if row.get('topic') == identity]
    if not attempts:
        return 'Not started'
    recent = attempts[-5:]
    if not recent[-1].get('match') or sum(row.get('match', False) for row in recent) * 2 < len(recent):
        return 'Needs work'
    if len(recent) < 3 or not all(row.get('match') for row in recent):
        return 'Getting there'
    return 'Solid'
