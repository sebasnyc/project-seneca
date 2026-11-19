"""Opt-in aggregate activity. Payloads are limited to fixed names and counters."""
from collections import Counter
from datetime import datetime
import json
import os
from pathlib import Path
import sys
import tempfile
from urllib.parse import urlsplit
from . import __version__


try:
    TELEMETRY_URL = json.loads(Path(__file__).with_name('release_config.json').read_text(encoding='utf-8'))['telemetry_url']
except (OSError, ValueError, KeyError):
    TELEMETRY_URL = ''


def allowed_endpoint(value):
    try:
        url = urlsplit(value)
        return (value if url.scheme == 'https' and url.hostname and not url.username and not url.password
                and url.port in (None, 443) and not url.query and not url.fragment else '')
    except (ValueError, TypeError):
        return ''


ENDPOINT = allowed_endpoint(TELEMETRY_URL)
COUNTS = frozenset({'blocks_manual', 'blocks_from_nudge', 'captures', 'reviews', 'crashes'})
KINDS = frozenset({'morning', 'before_class', 'after_class', 'study_gap', 'deadline', 'review', 'weekly'})
NUDGE_COUNTS = frozenset(f'{kind}_{action}' for kind in KINDS
                         for action in ('shown', 'accepted', 'dismissed'))


class Usage:
    def __init__(self, owner):
        self.owner = owner
        self.network = None
        self.offered = None
        self.attempted = None

    @property
    def enabled(self):
        return self.owner.profile is not None and self.owner.profile.data.get('usage_opt_in') is True

    def path(self):
        return self.owner.profile.file.root / 'usage-counts.json'

    def last(self):
        if not self.enabled:
            return {}
        try:
            path = self.path()
            if not path.is_symlink() and path.stat().st_size <= 4096:
                saved = json.loads(path.read_text(encoding='utf-8'))
                if isinstance(saved, dict):
                    return self.payload(saved.get('day', ''), saved)
        except (OSError, ValueError):
            pass
        return {}

    def payload(self, day, counts):
        result = {'day': day if isinstance(day, str) and len(day) == 10 else '',
                  'days_active': 1, 'app_version': __version__, 'os': sys.platform}
        for field in COUNTS | NUDGE_COUNTS:
            value = counts.get(field)
            if type(value) is int and 0 < value <= 100000:
                result[field] = value
        return result

    def record(self, field=None, amount=1):
        if not self.enabled:
            return
        now = datetime.now().astimezone().date().isoformat()
        last = self.last()
        if last and last['day'] != now:
            self.post(last)
        counts = Counter(last if last.get('day') == now else {})
        if field in COUNTS | NUDGE_COUNTS and type(amount) is int and 0 < amount <= 1000:
            counts[field] = min(100000, counts[field]+amount)
        payload = self.payload(now, counts)
        path = self.path()
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.is_symlink():
                return
            handle, temporary = tempfile.mkstemp(prefix='.usage-', dir=path.parent)
            try:
                with os.fdopen(handle, 'w', encoding='utf-8') as stream:
                    json.dump(payload, stream, sort_keys=True)
                os.replace(temporary, path)
            finally:
                Path(temporary).unlink(missing_ok=True)
        except OSError:
            return

    def post(self, payload):
        if not ENDPOINT:
            return True
        if self.offered == payload['day']:
            return True
        if self.network or self.attempted == payload['day']:
            return False
        from PySide6.QtCore import QTimer, QUrl, QByteArray
        from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
        self.attempted = payload['day']
        manager = QNetworkAccessManager(self.owner)
        request = QNetworkRequest(QUrl(ENDPOINT))
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, 'application/json')
        request.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute,
                             QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
        request.setTransferTimeout(10000)
        reply = manager.post(request, QByteArray(json.dumps({key: value for key, value in payload.items() if key != 'day'}, separators=(',', ':')).encode()))
        self.network = (manager, reply)

        def finished():
            self.network = None
            status = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
            success = reply.error() == QNetworkReply.NetworkError.NoError and status is not None and 200 <= status < 300
            reply.deleteLater()
            manager.deleteLater()
            if success and self.enabled:
                self.offered = payload['day']
                QTimer.singleShot(0, self.record)

        reply.finished.connect(finished)
        return False

    def record_crashes(self):
        recorder = self.owner.crash_recorder
        if not recorder or not self.enabled:
            return
        try:
            reports = [row for row in recorder.store.load() if row.get('kind') in {'python_main', 'python_worker', 'renderer', 'previous_session_ended'}]
        except (ValueError, OSError):
            return
        seen = set(self.owner.profile.data.get('counted_crash_reports', []))
        identities = [row['id'] for row in reports][:30]
        count = sum(identity not in seen for identity in identities)
        self.owner.profile.put('counted_crash_reports', identities)
        if count:
            self.record('crashes', count)

    def delete(self):
        if not self.owner.profile:
            return
        self.owner.profile.put('usage_opt_in', False)
        self.owner.profile.data.pop('counted_crash_reports', None)
        if self.network:
            self.network[1].abort()
        try:
            self.path().unlink(missing_ok=True)
        except OSError:
            return False
        return True
