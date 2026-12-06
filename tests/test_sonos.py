"""Offline Sonos playback tests."""
import asyncio
import sys
import types
from jingle_rails.audio import SonosMusic

def test_sonos_music_play_and_stop(monkeypatch):
    calls = []
    class FakeSpeaker:
        player_name = "Living Room"
        is_coordinator = True
        volume = 45
        def play_from_queue(self, index):
            calls.append(("play", index))
        def stop(self):
            calls.append(("stop",))
    speaker = FakeSpeaker()
    class ShareLinkPlugin:
        def __init__(self, target):
            assert target is speaker
        def add_share_link_to_queue(self, url):
            calls.append(("enqueue", url))
            return 4
    soco = types.ModuleType("soco")
    soco.discover = lambda timeout: {speaker}
    plugins = types.ModuleType("soco.plugins")
    sharelink = types.ModuleType("soco.plugins.sharelink")
    sharelink.ShareLinkPlugin = ShareLinkPlugin
    monkeypatch.setitem(sys.modules, "soco", soco)
    monkeypatch.setitem(sys.modules, "soco.plugins", plugins)
    monkeypatch.setitem(sys.modules, "soco.plugins.sharelink", sharelink)
    async def exercise():
        music = SonosMusic(True, 0.20, "Living Room", "https://open.spotify.com/track/test")
        await music.start()
        await music.task
        assert speaker.volume == 20
        await music.stop()
        assert speaker.volume == 45
    asyncio.run(exercise())
    assert calls == [("enqueue", "https://open.spotify.com/track/test"), ("play", 3), ("stop",)]

def test_sonos_disabled_does_not_connect():
    async def exercise():
        music = SonosMusic(False, 0.2, "Living Room", "https://open.spotify.com/track/test")
        await music.start()
        await music.stop()
        assert music.task is None
    asyncio.run(exercise())
