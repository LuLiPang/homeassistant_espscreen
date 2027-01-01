"""Finite credential-free synthetic Store startup; no native jobs or service IO.

Normal main/create_app are live. Session/HA transport, listener/runner lifetimes,
long-lived gather and non-firmware startup callbacks are disclosed synthetic seams.
Re-anchored to 0.4.127: the controllers' start methods replace the inline plugins_counting_start
of 0.4.124.
This is not full app/image startup or whole-program no-OTA certification.
"""
import asyncio
import contextlib
import importlib
import os
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch

import core
import firmware
import plugins
import server
import updates

ROOT = Path(__file__).resolve().parents[1]
PROFILE = b"# synthetic profile\r\nsubstitutions:\r\n  GITHUB_REF: 'dev' # exact\r\nesphome:\r\n  name: hall\r\npackages:\r\n  display:\r\n    url: https://github.com/MaxGramser/homeassistant_espscreen\r\n    ref: dev # retained\r\n    files: [packages/cyd.yaml]\r\n  local_overrides: !include hall.local.yaml\r\n"

class StorePolicy(unittest.TestCase):
    def tearDown(self):
        core.set_channel(None)
        core.set_version(None)

    def test_store_version_is_not_a_firmware_tag(self):
        core.set_version('0.4.127.1')
        self.assertEqual(core.app_version(), '0.4.127.1')
        for channel in (None, 'main', 'dev'):
            core.set_channel(channel)
            self.assertIsNone(core.release_ref())
            self.assertIsNone(core.ref())

    def test_manager_provenance_is_independent_and_fixed(self):
        policy = importlib.import_module('store_policy')
        self.assertEqual(policy.MANAGER_VERSION, '0.4.140')
        self.assertEqual(policy.MANAGER_COMMIT, '2408744171451e6cf2cbe0fdc2e9538f4c84bfba')
        self.assertEqual(policy.STORE_VERSION, '0.4.140.2')
        # Approved immutable firmware source policy (reviewed 20261225).
        self.assertEqual(policy.FIRMWARE_POLICY, {
            'repository': 'https://github.com/LuLiPang/homeassistant_espscreen',
            'ref': 'screens-v0.4.135.1',
            'commit': 'b35aebcf3e53b69bc5fcd563308c1d52f0fca441',
        })
        self.assertEqual(policy.require_firmware_policy(), policy.FIRMWARE_POLICY)
        with patch.dict(os.environ, {'SCREEN_CHANNEL': 'dev', 'GITHUB_REF': 'main'}):
            # Automatic firmware work stays held; only new installation is allowed.
            self.assertTrue(policy.automatic_firmware_held())
            self.assertIsNone(core.ref())

    def test_new_profile_preparation_writes_profile_under_approved_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            owner = firmware.Firmware(Path(tmp)/'profiles', tmp)
            result = owner.create({'board': 'cyd', 'name': 'hall', 'friendly_name': 'Hall',
                                   'wifi_ssid': 'TestNet', 'wifi_password': 'testpass123'})
            self.assertEqual(result['file'], 'hall.yaml')
            self.assertTrue((Path(tmp)/'profiles'/'hall.yaml').is_file())
            self.assertTrue((Path(tmp)/'profiles'/'hall.local.yaml').is_file())
            written = (Path(tmp)/'profiles'/'hall.yaml').read_text()
            self.assertIn('url: https://github.com/LuLiPang/homeassistant_espscreen', written)
            self.assertIn('ref: screens-v0.4.135.1', written)
            self.assertIn('GITHUB_REF: "screens-v0.4.135.1"', written)
            self.assertIn('GITHUB_URL: "https://github.com/LuLiPang/homeassistant_espscreen"', written)
            self.assertIn('GITHUB_RAW: "https://raw.githubusercontent.com/LuLiPang/homeassistant_espscreen"', written)
            self.assertNotIn('ref: None', written)
            self.assertNotIn('MaxGramser', written)

    def test_bridge_preparation_proceeds_under_approved_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            owner = firmware.Firmware(Path(tmp)/'profiles', tmp)
            owner.create({'board': 'cyd', 'name': 'hall', 'friendly_name': 'Hall',
                          'wifi_ssid': 'TestNet', 'wifi_password': 'testpass123'})
            self.assertEqual(owner.bridge('hall.yaml'), 'hall.bridge.yaml')
            self.assertTrue((Path(tmp)/'profiles'/'hall.bridge.yaml').is_file())
            bridge = (Path(tmp)/'profiles'/'hall.bridge.yaml').read_text()
            self.assertIn('url: https://github.com/LuLiPang/homeassistant_espscreen', bridge)
            self.assertIn('ref: screens-v0.4.135.1', bridge)
            self.assertIn('GITHUB_URL: \"https://github.com/LuLiPang/homeassistant_espscreen\"', bridge)
            self.assertNotIn('ref: None', bridge)

    def test_follow_release_preserves_exact_refs_and_missing_override(self):
        for channel in (None, 'main', 'dev'):
            with self.subTest(channel=channel), tempfile.TemporaryDirectory() as tmp:
                core.set_channel(channel)
                path = Path(tmp)/'hall.yaml'
                path.write_bytes(PROFILE)
                owner = firmware.Firmware(tmp, tmp)
                self.assertEqual(owner.follow_release(), [])
                self.assertEqual(path.read_bytes(), PROFILE)
                self.assertFalse((Path(tmp)/'hall.local.yaml').exists())

    def test_automatic_owners_return_before_state_or_queue_access(self):
        # Uninitialised owners prove the hold precedes any state access/mutation.
        self.assertIsNone(plugins.Plugins.settle(plugins.Plugins.__new__(plugins.Plugins)))
        self.assertIsNone(plugins.Plugins._resume(plugins.Plugins.__new__(plugins.Plugins), 'hall', []))
        self.assertIsNone(plugins.Plugins._after_offline(plugins.Plugins.__new__(plugins.Plugins), 'hall', []))
        self.assertIsNone(updates.Updater.look(updates.Updater.__new__(updates.Updater)))
        with self.assertRaisesRegex(ValueError, 'automatic firmware'):
            updates.Updater.launch(updates.Updater.__new__(updates.Updater), ['hall'], automatic=True)

    def test_explicit_existing_update_route_is_not_globally_disabled(self):
        owner = updates.Updater.__new__(updates.Updater)
        line = Mock()
        owner.manager = SimpleNamespace(build_queue=line)
        owner.bridging = {}
        owner.current_id = lambda key: key
        owner.screen = lambda key: {'id': key}
        owner.resolve = lambda screen: ('hall.yaml', 'hall.invalid')
        owner.launch(['hall'], automatic=False)
        line.add.assert_called_once()

    def test_no_inherited_actions_discovered_and_retained_bytes_exact(self):
        self.assertEqual(list((ROOT/'.github/workflows').glob('*.yml')), [])
        self.assertEqual(list((ROOT/'.github/workflows').glob('*.yaml')), [])
        # Exact original bytes independently checked against predecessor in evidence.
        self.assertEqual(len(list((ROOT/'.github/workflows-disabled').glob('*.yml'))), 6)

class ExplicitExistingProfile(unittest.IsolatedAsyncioTestCase):
    async def test_explicit_build_keeps_ref_and_github_ref_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'hall.yaml'
            path.write_bytes(PROFILE)
            owner = firmware.Firmware(tmp, tmp)
            owner.run = AsyncMock()
            core.set_channel('main')
            core.set_version('0.4.127.1')
            try:
                with patch('shutil.which', return_value='/synthetic/esphome'), patch('subprocess.Popen', side_effect=AssertionError('native process')):
                    owner.start({'file':'hall.yaml', 'action':'build'})
                    await owner.task
                self.assertEqual(path.read_bytes(), PROFILE)
                owner.run.assert_awaited_once()
            finally:
                core.set_channel(None)
                core.set_version(None)

class SyntheticStartup(unittest.IsolatedAsyncioTestCase):
    async def test_normal_entry_holds_existing_pending_states_without_io(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            base = Path(tmp)
            profiles = base/'profiles'; profiles.mkdir()
            data = base/'data'; data.mkdir()
            path = profiles/'hall.yaml'; path.write_bytes(PROFILE)
            # Finite synthetic pending bridge/nightly and plugin records, never production data.
            (data/'updates.json').write_text('{"version":1,"auto":true,"bridging":{"hall":{"profile":"hall.yaml","host":"hall.invalid"}}}')
            before = {p.relative_to(base).as_posix(): p.read_bytes() for p in base.rglob('*') if p.is_file()}
            manager = SimpleNamespace()
            manager.firmware = firmware.Firmware(profiles, data)
            manager.updates = updates.Updater(manager, data/'updates.json')
            plugin = plugins.Plugins.__new__(plugins.Plugins)
            plugin.manager = manager
            plugin.started_at = 0
            plugin.store = Mock()
            plugin.store.everywhere.return_value = {'hall': [
                {'id':'pending','version':'1','state':'building'},
                {'id':'offline','version':'1','state':'failed','kind':'offline'}]}
            plugin.running = lambda: {}
            plugin.counting = AsyncMock()
            manager.plugins = plugin
            manager.build_queue = Mock()
            manager.build_queue.on_the_way.return_value = False
            manager.screen = lambda key: {'id': key, 'online': True}
            manager.updates.resolve = lambda screen: ('hall.yaml', 'hall.invalid')
            plugin._waited = set()
            # 0.4.127: main() also passes manager.zoom to picture_links.web_app (patched to None).
            for name in ('links', 'live', 'talks', 'files', 'storage', 'zoom'):
                setattr(manager, name, object())
            # 0.4.127 controller starts (Builds, Reports) and Manager.loops: inert, no IO.
            manager.build_server = SimpleNamespace(start=Mock())
            manager.build_files = SimpleNamespace(measure=AsyncMock())
            manager.feedback = SimpleNamespace(start=Mock())
            manager.reports = SimpleNamespace(watch=Mock())
            manager.own_boards = SimpleNamespace(recompute=AsyncMock())
            manager.loops = lambda: []
            # 0.4.127 Preview controller: the drawn-text ahead cache hooks are assigned in __init__.
            manager.ahead = SimpleNamespace(draw=None, versions=None)
            manager.ha = SimpleNamespace(online=True)
            manager.updates.busy = lambda: False
            manager.updates.screen = lambda key: {'id':key,'online':True}
            manager.updates.launch = Mock(side_effect=AssertionError('queue admission'))
            plugin._queue = Mock(side_effect=AssertionError('queue admission'))
            plugin.apply = AsyncMock(side_effect=AssertionError('queue admission'))
            # The real route factory needs read-only manager attributes, but no full Manager construction.
            route_manager = Mock(wraps=manager)
            route_manager.plugins = plugin
            route_manager.firmware = manager.firmware
            route_manager.updates = manager.updates
            route_manager.path = data/'screens.json'
            app_factory = server.create_app
            callback_names = []
            def make_app(owned, development):
                app = app_factory(owned, development)
                callback_names.extend(callback.__name__ for callback in app.on_startup)
                return app
            class Runner:
                def __init__(self, app, **kw): self.app = app
                async def setup(self):
                    if self.app is None: return
                    # 0.4.127: startup wiring moved from an inline plugins_counting_start to the
                    # controllers' own start methods; every startup callback runs here.
                    for callback in self.app.on_startup:
                        await callback(self.app)
                async def cleanup(self):
                    task = getattr(plugin, 'counting_task', None)
                    if task:
                        task.cancel()
                        with contextlib.suppress(asyncio.CancelledError): await task
                    resume = getattr(plugin, 'resume_task', None)
                    if resume:
                        resume.cancel()
                        with contextlib.suppress(asyncio.CancelledError): await resume
            class Session:
                async def __aenter__(self): return self
                async def __aexit__(self, *args): pass
            session = Session()
            async def site_start(): pass
            async def gather(*coros):
                for coro in coros: coro.close()
                # Exercise automatic owners with retained pending states after actual main setup.
                manager.updates.look()
                plugin.settle()
                await asyncio.sleep(0)
            stack.enter_context(patch.dict(os.environ, {'SUPERVISOR_TOKEN':'synthetic-placeholder-not-a-credential', 'SCREEN_DATA':str(data)}, clear=True))
            stack.enter_context(patch.object(server, 'ClientSession', return_value=session))
            stack.enter_context(patch.object(server, 'addon_self', AsyncMock(return_value=('00a6d3d1_esp_screen_manager','0.4.127.1'))))
            stack.enter_context(patch.object(server, 'HomeAssistant', return_value=SimpleNamespace(run=AsyncMock())))
            stack.enter_context(patch.object(server, 'Manager', return_value=route_manager))
            stack.enter_context(patch.object(server, 'create_app', side_effect=make_app))
            stack.enter_context(patch.object(server.web, 'AppRunner', Runner))
            stack.enter_context(patch.object(server.web, 'TCPSite', return_value=SimpleNamespace(start=site_start)))
            stack.enter_context(patch.object(server.picture_links, 'web_app', return_value=None))
            stack.enter_context(patch.object(server.picture_links, 'open_port', AsyncMock()))
            stack.enter_context(patch.object(server.asyncio, 'gather', side_effect=gather))
            # All manager loops are inert coroutine producers, not background work.
            for name in ('run','history_loop','alert_loop','doorbell_loop','call_loop','tile_loop','card_history_loop','energy_loop','camera_loop','card_options_loop','calendar_loop','todo_loop','saver_menu_loop','button_loop','storage_loop','media_loop','pairing_loop','photo_loop','video_loop','debug_sensor_loop','plugin_loop'):
                setattr(route_manager, name, AsyncMock())
            route_manager.update_notice = SimpleNamespace(run=AsyncMock())
            plugin.loop = AsyncMock()
            with patch('socket.socket.connect', side_effect=AssertionError('network')), patch('socket.socket.bind', side_effect=AssertionError('listener')), patch('subprocess.Popen', side_effect=AssertionError('process')):
                await server.main()
            self.assertTrue(callback_names)
            # The Plugins controller's start sets counting_task; the held policy keeps resume_task unset.
            self.assertIsNotNone(getattr(plugin, 'counting_task', None))
            self.assertIsNone(getattr(plugin, 'resume_task', None))
            plugin._queue.assert_not_called()
            plugin.apply.assert_not_called()
            plugin.store.put.assert_not_called()
            manager.updates.launch.assert_not_called()
            self.assertEqual(path.read_bytes(), PROFILE)
            self.assertFalse((profiles/'hall.local.yaml').exists())
            after = {p.relative_to(base).as_posix(): p.read_bytes() for p in base.rglob('*') if p.is_file()}
            self.assertEqual(after, before)
