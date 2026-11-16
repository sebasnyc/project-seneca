import json
import unittest
from PySide6.QtCore import QUrl
from seneca_desktop.geometry import Rect, clamp_position, home_position
from seneca_desktop.web_runtime import AvatarBridge, ASSETS, LocalOnly, ORIGIN, asset_path

class PlacementTests(unittest.TestCase):
    def test_negative_monitor_origins_and_taskbar_reserved_area(self):
        work = Rect(-1920, 40, 1920, 1000)
        self.assertEqual(home_position(320, 410, work), (-340, 610))
        self.assertEqual(clamp_position(-5000, -5000, 320, 410, work), (-1920, 40))
        self.assertEqual(clamp_position(5000, 5000, 320, 410, work), (-320, 630))

    def test_dense_position_sweep_stays_recoverable(self):
        for work in [Rect(0,0,1920,1040), Rect(-1280,-100,1280,720), Rect(0,0,240,300)]:
            for x in range(-4000,4000,137):
                a,b = clamp_position(x,-x,320,410,work)
                self.assertGreaterEqual(a,work.x)
                self.assertLessEqual(a,work.x+max(0,work.width-320))
                self.assertGreaterEqual(b,work.y)
                self.assertLessEqual(b,work.y+max(0,work.height-410))

class AssetTests(unittest.TestCase):
    def test_packaged_assets_are_the_only_local_files_served(self):
        for name in ASSETS:
            self.assertIsNotNone(asset_path(QUrl('seneca://avatar'+name)))
        for url in ['file:///etc/passwd', 'https://example.com',
                    'seneca://avatar/../requirements.txt', 'seneca://other/index.html',
                    'seneca://avatar/index.html?path=/etc/passwd',
                    'seneca://user:pass@avatar/index.html', 'seneca://avatar/index.html#extra']:
            self.assertIsNone(asset_path(QUrl(url)),url)

    def test_network_requests_are_blocked(self):
        class Request:
            def __init__(self,url):self.url=QUrl(url);self.blocked=False
            def requestUrl(self):return self.url
            def block(self,value):self.blocked=value
        blocker=LocalOnly()
        for url in ['https://example.com', 'http://127.0.0.1:8888',
                    'file:///etc/passwd','ws://localhost:8080', 'qrc:///other.js']:
            request=Request(url);blocker.interceptRequest(request);self.assertTrue(request.blocked,url)
        for url in ['seneca://avatar/index.html','qrc:///qtwebchannel/qwebchannel.js']:
            request=Request(url);blocker.interceptRequest(request);self.assertFalse(request.blocked,url)

class BridgeTests(unittest.TestCase):
    def test_malformed_renderer_status_is_rejected(self):
        valid={'action':'idle','paused':False,'sound':False,'pose':{'yaw':0.2}}
        self.assertEqual(AvatarBridge._parse(json.dumps(valid)), valid)
        for raw in ['bad', '[]', '{}', 'x'*20000,
                    json.dumps({**valid,'action':'execute'}),
                    json.dumps({**valid,'sound':'false'}),
                    json.dumps({**valid,'pose':{'yaw':float('nan')}})]:
            self.assertIsNone(AvatarBridge._parse(raw))

    def test_commands_use_structured_json(self):
        bridge=AvatarBridge();sent=[];bridge.command.connect(sent.append)
        bridge.send('pose',value='sit')
        self.assertEqual(json.loads(sent[0]),{'type':'pose','value':'sit'})

if __name__=='__main__':unittest.main()
