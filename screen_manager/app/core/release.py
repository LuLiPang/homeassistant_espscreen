"""Where this app and its screens come from: the repository, the app's channel (main or dev) and the release a screen
builds from (docs/RELEASING.md)."""
import os
import re


REPO = 'https://github.com/MaxGramser/homeassistant_espscreen'

# The branch a screen's YAML builds its board package from. Which boards there are is boards.json's (BOARD_KEYS).
REF = 'main'

# The app's channel (docs/RELEASING.md, "Testing dev"): the branch of this repository the app was added from. The
# Supervisor names an app `<hash>_<slug>`, the hash being the first eight characters of the sha1 of the repository URL
# as it was added, in lower case (supervisor/store/utils.py, get_hash_from_repository). So the URL with `#dev` is
# another app, with data of its own, and its screens build from dev. Any other hash (a local copy, a fork, another
# spelling of the URL) has no channel: new screens build from main, existing ones keep the `ref:` they have. Without a
# Supervisor (Docker, docs/DOCKER.md) SCREEN_CHANNEL names it, which the image GitHub builds from dev carries
# (.github/workflows/docker.yml); unset, there is none.
CHANNELS = {'ec8ae0ed': 'main', 'fa6a7b50': 'dev'}
_CHANNEL = None


def channel_of(slug):
    """'main' or 'dev' for the slug of an app added from this repository's URL or its `#dev` URL, else None."""
    if not isinstance(slug, str) or '_' not in slug:
        return None
    return CHANNELS.get(slug.split('_', 1)[0])


def start_channel(slug, environ=os.environ):
    """The channel at the start (server.main): the slug's under the Supervisor, SCREEN_CHANNEL without one."""
    if slug:
        return channel_of(slug)
    value = str(environ.get('SCREEN_CHANNEL') or '').strip()
    return value if value in CHANNELS.values() else None


def set_channel(channel):
    """The channel this app runs in, found once at the start (server.main)."""
    global _CHANNEL
    _CHANNEL = channel if channel in CHANNELS.values() else None


def channel():
    """'main', 'dev', or None when this app was not added from this repository."""
    return _CHANNEL


def plugins_enabled():
    """Plugins (docs/PLUGINS.md) are on in every app since 0.4.87 (before, in the dev app only). The one switch: false
    takes the Plugins page, its routes and its loops out of the app again."""
    return True


# Historical upstream behavior (not a firmware-policy grant for this Store distribution):
# The release a screen of the stable app builds from (app 0.4.85): the tag tools/release.py publish makes of this app's
# own version, so every build of a screen, also one Home Assistant's firmware update or ESPHome Device Builder starts,
# makes the firmware this app knows. Newer firmware reaches a screen only after the app is updated: the app then
# points its screens at its new tag, and offers their Update. main moves on with every release; a screen that built
# from main got the newest firmware on an app that had never heard of it.
RELEASE_TAG = re.compile(r'^screens-v\d+\.\d+\.\d+$')
_APP_VERSION = None


def set_version(version):
    """Store/display version from the Supervisor; independent of Manager/firmware provenance."""
    global _APP_VERSION
    _APP_VERSION = version if isinstance(version, str) and re.fullmatch(r'\d+\.\d+\.\d+(?:\.\d+)?', version) else None


def app_version():
    return _APP_VERSION


def release_ref():
    """No firmware release is selected by this private Store/display revision."""
    # The Store revision is display metadata, never an upstream firmware tag.
    return None


def ref():
    """No new firmware default without a separately approved immutable source policy."""
    # No approved firmware source policy: neither slug nor SCREEN_CHANNEL may
    # silently choose mutable main/dev or derive a tag from a Store revision.
    return None


def our_ref(value):
    """A `ref:` the app may move: main, dev or one of its own release tags. A tag, a commit, a branch or a fork the
    owner chose stays theirs."""
    return isinstance(value, str) and (value in CHANNELS.values() or bool(RELEASE_TAG.match(value)))


def is_our_url(url):
    """Whether a package `url:` pulls this project's board package: the upstream repository, or the approved
    immutable firmware source repository of this Store distribution (20261225)."""
    if not isinstance(url, str):
        return False
    if REPO in url:
        return True
    import store_policy
    policy = store_policy.FIRMWARE_POLICY
    return isinstance(policy, dict) and policy.get('repository') in url
