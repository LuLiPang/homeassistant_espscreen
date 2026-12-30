#!/usr/bin/env python3
"""Fail-closed private candidate source admission. Does not admit publication or startup."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

# 0.4.129.1 repo-backed round (migrated from 0.4.127.1, 20261225) (owner-adjudicated 20261224, D-R1/D-R2): BASE is the upstream
# 0.4.127 structural baseline (the fork delta over it is the overlay ALLOWED describes); the
# 0.4.124-era private base 628f8a4 is recorded as provenance private_base and stays the byte
# source for the fork's Traditional-Chinese fonts. PREDECESSOR is the official 0.4.124 release
# whose workflow bytes are retained (the former eb12fe7 import commit is unreachable).
BASE = '8b93c116e7f03ddeea52068ab9f083cc777edc0e'
OFFICIAL = '8b93c116e7f03ddeea52068ab9f083cc777edc0e'
FORK = 'd3448a6134bda836260829b0f975dc486b89617b'
PREDECESSOR = 'f4f30b3d0f4e85e82401521c24e67c83370490bd'
FORK_TC_BASE = '628f8a4137c3e0d019b2f8a54604755fbb3a6ffd'
VERSION = '0.4.137.1'
URL = 'https://github.com/LuLiPang/homeassistant_espscreen'
IMAGE = 'ghcr.io/lulipang/tessera-screen-manager-zh-hant'
ALLOWED = {'repository.yaml', 'screen_manager/config.yaml', 'screen_manager/Dockerfile',
           'tools/store_release_gate.py', 'tools/build_store_candidate.sh',
           'tests/test_store_release_gate.py', 'docs/PRIVATE_STORE_RELEASE.md',
           'release/private-store-provenance.json', 'screen_manager/app/fonts/NotoSansTC-OFL.txt',
           'screen_manager/app/PROJECT_LICENSE.txt', 'tests/test_store_source_policy.py',
           'docs/BUILDS.md', 'docs/RELEASING.md'}
# Fork-owned tools and the store-revision changelog entry (D-R3/D-R4, 20261224).
ALLOWED |= {'tools/make_han_faces.py', 'web/wasm/test_traditional_chinese.mjs',
            'screen_manager/CHANGELOG.md'}
# 0.4.127.1: the 0.4.124-era flat-module repairs re-anchored onto the package structure.
REPAIRS = {'screen_manager/app/'+name for name in
           ('core/release.py', 'core/installation.py', 'firmware/edits.py', 'firmware/bridge.py',
            'firmware/jobs.py', 'plugins/building.py', 'routes/plugins.py', 'updates.py', 'store_policy.py')}
# 0.4.129.3: profile recognition accepts the approved firmware policy repository as ours.
ALLOWED |= {'screen_manager/app/firmware/profile_yaml.py'}
# 0.4.129.4 (owner-approved 20261225): board packages fetch their components and fonts from the
# repository the screen was built from (GITHUB_URL/GITHUB_RAW substitutions, defaulting to
# upstream), so a fork-only immutable ref no longer fails on the upstream repository. The board
# files are regenerated from tools/generate_entries.py; packages/bridge.yaml is hand-written.
GENERATED_BOARD_PACKAGES = {'packages/bridge.yaml', 'packages/crowpanel101.yaml',
                            'packages/cyd.yaml', 'packages/cyd9342.yaml',
                            'packages/freenovefnk0104s.yaml', 'packages/guition.yaml',
                            'packages/hosyond40.yaml', 'packages/jc1060p470.yaml',
                            'packages/jc1060p470v2.yaml', 'packages/jc3248w535.yaml',
                            'packages/jc4880p443.yaml', 'packages/jc8012p4a1.yaml',
                            'packages/jc8012p4a1v2.yaml', 'packages/jc8012p4a1v3.yaml',
                            'packages/jc8048w550ci.yaml', 'packages/reterminald1001.yaml',
                            'packages/reterminale1001.yaml', 'packages/reterminalsticky.yaml',
                            'packages/sensecapd1.yaml', 'packages/sunton8048s070.yaml',
                            'packages/tab5.yaml', 'packages/waveshare101.yaml',
                            'packages/waveshare101v3.yaml', 'packages/waveshare35.yaml',
                            'packages/waveshare43.yaml', 'packages/waveshare43c.yaml',
                            'packages/waveshare4b.yaml', 'packages/waveshare4v4.yaml',
                            'packages/waveshare5.yaml', 'packages/waveshare7.yaml',
                            'packages/waveshare7b.yaml', 'packages/wavesharep4.yaml',
                            'packages/wavesharep47.yaml', 'packages/wavesharep47b.yaml',
                            'packages/wt32sc01plus.yaml'}
ALLOWED |= GENERATED_BOARD_PACKAGES | {'tools/generate_entries.py'}
# Owner-approved 20261223 locale repair (0.4.124.2): eight Simplified-character
# strings corrected in the served locale and mirrored in its compiled web bundle.
# The bundle filename embeds a content hash; a future full web rebuild regenerates
# it, so update this set to the new filename when that happens.
REVIEWED_LOCALE_REPAIRS = {'screen_manager/translations/zh-Hant.json',
                           'screen_manager/app/static/assets/zh-Hant-D_MQnHaf.js'}
# Fork Traditional-Chinese font files: not carried by the upstream structural baseline. The
# license text keeps its fork-private-base anchor (D-R3, 20261224); the Han faces were
# rebuilt by tools/make_han_faces.py under the CJK glyph-chain repair (owner-approved
# 20261224) with the expanded letter table that upstream 0.4.127's new zh-Hant
# translations need, so their rebuilt bytes are pinned by sha256 instead.
FORK_TC_FONT_SHA256 = {'fonts/NotoSansTC-han-400.ttf': '6024ba3f4d764153950a8c0fc6fc94a74d356404dc4043045fec49bde4ee3b43',
                       'fonts/NotoSansTC-han-500.ttf': 'e04265413c87749e67112cc1c27b51e8858a6780b385d97655e6dd56c995748c',
                       'fonts/NotoSansTC-han-700.ttf': '378eefc2b9ee2ce5c0975dad27ba29f206b5b01b3d1666ad201d59fe2bf489af',
                       'screen_manager/app/fonts/NotoSansTC-han-400.ttf': '6024ba3f4d764153950a8c0fc6fc94a74d356404dc4043045fec49bde4ee3b43',
                       'screen_manager/app/fonts/NotoSansTC-han-500.ttf': 'e04265413c87749e67112cc1c27b51e8858a6780b385d97655e6dd56c995748c',
                       'screen_manager/app/fonts/NotoSansTC-han-700.ttf': '378eefc2b9ee2ce5c0975dad27ba29f206b5b01b3d1666ad201d59fe2bf489af'}
FORK_TC_FONTS = {'fonts/NotoSansTC-OFL.txt', 'fonts/NotoSansTC-han-400.ttf',
                 'fonts/NotoSansTC-han-500.ttf', 'fonts/NotoSansTC-han-700.ttf',
                 'screen_manager/app/fonts/NotoSansTC-han-400.ttf',
                 'screen_manager/app/fonts/NotoSansTC-han-500.ttf',
                 'screen_manager/app/fonts/NotoSansTC-han-700.ttf'}
# Build outputs, regenerated by the builds (npm run build for the editor bundle,
# web/wasm/build.sh for the preview): excluded from the base-delta and preserved-byte
# checks; guaranteed by rebuild evidence plus the presence/reference checks below
# (D-R3, 20261224; web preview outputs added by the CJK glyph-chain repair, owner-approved
# 20261224).
BUILD_OUTPUTS = ('screen_manager/app/static/assets/', 'screen_manager/app/static/index.html',
                 'screen_manager/app/static/drawer.json',
                 'web/src/wasm/firmware_preview', 'web/src/wasm/fonts/', 'web/src/wasm/renderer.json',
                 'web/wasm/generated/')
WORKFLOWS = ('build-cache.yml', 'ci.yml', 'docker.yml', 'ha-source.yml', 'preview.yml', 'prebuilt.yml')
ALLOWED |= REPAIRS | REVIEWED_LOCALE_REPAIRS | {'.github/'+directory+'/'+name for directory in
                    ('workflows', 'workflows-disabled') for name in WORKFLOWS}
# D-R3 completion (20261224, measured BASE 3e48ff7 -> candidate overlay delta): the fork's
# Traditional-Chinese font set, bridge scripts, translation test and TC-face wasm are part of
# the approved overlay over the upstream structural baseline.
ALLOWED |= FORK_TC_FONTS | {'bridges/zoom/pack.sh', 'bridges/zoom/run.sh',
                            'tests/test_addon_translations.py',
                            'web/src/wasm/firmware_preview_lite.wasm'}
# CJK glyph-chain repair (owner-approved 20261224): the merge had resolved these to
# the upstream bytes, dropping the fork's CJK wiring — the APP-preview tofu root
# cause. The repair re-anchors it onto the 0.4.127 structure: package font extras
# and the Han letter table, the han picker in drawn_text and map_card, the preview
# injection and baseline match, the TC preview test entry, their tests, and the two
# docs.
ALLOWED |= {'packages/core.yaml', 'packages/looks/standard.yaml',
            'packages/looks/compact.yaml', 'packages/features/large-title.yaml',
            'screen_manager/app/drawn_text.py', 'screen_manager/app/map_card.py',
            'web/wasm/preview_profiles.py', 'web/wasm/generate_host_ui.py',
            'web/wasm/test.sh', 'tests/test_script_glyphs.py',
            'tests/test_map_card.py', 'docs/TRANSLATING.md', 'docs/RESPONSIVE.md'}
# CJK glyph-chain repair, part 2 (owner-approved 20261224, "1a" + follow-up "a"): the
# rebuilt preview embeds the per-profile Han glyph tables (metadata), lifting the whole
# binary past the 8 MB canary, so that guard rises to 10 MB; Han pixels roughly doubled
# the packs, so the per-pack limit rises to 8 MB (tab5.bin lands at 5.96 MB, past the old 5 MB).
ALLOWED |= {'web/tests/packed-firmware.spec.ts', 'web/tests/page-gear-zh-hant.spec.ts'}

def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args])

def require(value, message):
    if not value:
        raise ValueError(message)

def publication_guard(action):
    require(action == 'check', 'publication is disallowed in phase 1')

def copy_sources(line):
    # Deliberately finite profile, not a general Dockerfile interpreter.
    parts = line.split()
    require(len(parts) == 3 and parts[0] == 'COPY', 'unsupported COPY/ADD profile')
    require(re.fullmatch(r'[A-Za-z0-9_.-]+', parts[1]) and parts[1] not in ('.', '..'),
            'unsupported COPY source')
    require(parts[2].startswith('/'), 'COPY destination must be absolute')
    return [parts[1]]

def check_distribution(root):
    """Static policy/provenance and workflow-discovery contract; no app execution."""
    tree = ast.parse((root/'screen_manager/app/store_policy.py').read_text())
    constants = {node.targets[0].id: ast.literal_eval(node.value) for node in tree.body
                 if isinstance(node, ast.Assign) and len(node.targets) == 1
                 and isinstance(node.targets[0], ast.Name)}
    require(constants.get('STORE_VERSION') == VERSION, 'Store/display policy version')
    require(constants.get('MANAGER_VERSION') == '0.4.137'
            and constants.get('MANAGER_COMMIT') == OFFICIAL, 'Manager provenance policy')
    require(constants.get('FIRMWARE_POLICY') == {
        'repository': 'https://github.com/LuLiPang/homeassistant_espscreen',
        'ref': 'screens-v0.4.135.1',
        'commit': 'b35aebcf3e53b69bc5fcd563308c1d52f0fca441',
    }, 'unapproved firmware policy')
    active = root/'.github/workflows'
    require(not any(active.glob('*.yml')) and not any(active.glob('*.yaml')),
            'inherited Actions still discoverable')
    kept = root/'.github/workflows-disabled'
    require({p.name for p in kept.iterdir()} == set(WORKFLOWS), 'retained workflow inventory')
    for name in WORKFLOWS:
        source = OFFICIAL if name == 'prebuilt.yml' else PREDECESSOR
        require((kept/name).read_bytes() == git(root, 'show', source+':.github/workflows/'+name),
                'retained workflow provenance bytes: '+name)

def check(root, expected):
    root = Path(root).resolve()
    require(re.fullmatch('[0-9a-f]{40}', expected), 'exact commit required')
    head = git(root, 'rev-parse', 'HEAD').decode().strip()
    require(head == expected, 'candidate commit mismatch')
    require(not git(root, 'status', '--porcelain', '--untracked-files=all'), 'candidate not clean')
    require(git(root, 'merge-base', '--is-ancestor', BASE, head) == b'', 'base ancestry')
    # PREDECESSOR ancestry is not asserted: the 0.4.124 release line is divergent
    # from upstream main's history in this shallow clone, so no graph path exists;
    # PREDECESSOR provenance is enforced by the workflow-byte check instead.
    check_distribution(root)
    changed = {x for x in git(root, 'diff', '--name-only', BASE, head).decode().splitlines()
               if not x.startswith(BUILD_OUTPUTS)}
    require(changed <= ALLOWED, 'unapproved base delta: '+str(sorted(changed-ALLOWED)))
    require(git(root, 'rev-parse', 'refs/private/official-04137').decode().strip() == OFFICIAL, 'official provenance ref')
    require(git(root, 'rev-parse', 'refs/private/fork-main-04137').decode().strip() == FORK, 'fork provenance ref')
    # FORK ancestry over OFFICIAL is not asserted: fork main and upstream main
    # are divergent lines in this shallow clone; FORK provenance is enforced by
    # the refs/private/fork-main-04137 identity and provenance JSON checks instead.
    official = git(root, 'show', OFFICIAL+':screen_manager/config.yaml').decode()
    require('version: "0.4.137"' in official, 'official manifest version')
    require(git(root, 'rev-parse', 'refs/tags/screens-v0.4.137').decode().strip() == OFFICIAL, 'official tag identity')
    provenance = json.loads((root/'release/private-store-provenance.json').read_text())
    require(provenance['base'] == BASE and provenance['official_commit'] == OFFICIAL
            and provenance['fork_default_commit'] == FORK and provenance['publication_allowed'] is False
            and provenance['official_tag'] == 'screens-v0.4.137'
            and provenance['official_version'] == '0.4.137'
            and provenance['source_predecessor'] == PREDECESSOR
            and provenance['firmware_policy'] is None
            and provenance['automatic_firmware_held'] is True,
            'provenance mismatch')
    config = (root/'screen_manager/config.yaml').read_text()
    for token in ('version: "'+VERSION+'"', 'slug: esp_screen_manager', 'arch: [aarch64, amd64]',
                  'name: Tessera Screen Manager（繁體中文）', 'image: '+IMAGE, 'url: '+URL):
        require(token in config.splitlines(), 'manifest token mismatch: '+token)
        key = token.split(':', 1)[0]
        require(len(re.findall(r'^'+re.escape(key)+r':', config, re.M)) == 1, 'duplicate manifest key: '+key)
    require('url: '+URL in (root/'repository.yaml').read_text().splitlines(), 'stable repository URL')
    ctx = root/'screen_manager'
    require(not (ctx/'.dockerignore').exists() and not (ctx/'Dockerfile.dockerignore').exists(),
            'ignore policies need explicit review')
    docker = (ctx/'Dockerfile').read_text()
    copies=[]
    for line in docker.splitlines():
        if line.lstrip().startswith(('COPY ', 'ADD ')):
            copies.extend(copy_sources(line))
    require(copies == ['requirements.txt','app','translations','CHANGELOG.md'], 'COPY contract changed')
    for token in ('org.opencontainers.image.revision="${SOURCE_REVISION}"',
                  'org.opencontainers.image.source="'+URL+'"', 'ARG SOURCE_REVISION'):
        require(token in docker, 'missing immutable image label')
    names = git(root, 'ls-tree', '-r', '--name-only', '-z', head).split(b'\0')
    tracked = {x.decode() for x in names if x}
    inputs={}
    for source in copies:
        prefix='screen_manager/'+source
        members=sorted(x for x in tracked if x == prefix or x.startswith(prefix+'/'))
        require(members, 'empty COPY source: '+source)
        source_path = root/prefix
        actual = set()
        for path in ([source_path] if source_path.is_file() else source_path.rglob('*')):
            require(not path.is_symlink(), 'symlink in COPY closure')
            if path.is_dir():
                continue
            require(path.is_file(), 'nonregular COPY closure')
            actual.add(path.relative_to(root).as_posix())
        require(actual == set(members), 'COPY filesystem inventory mismatch (including ignored files)')
        for member in members:
            path=root/member
            require(path.is_file() and not path.is_symlink(), 'nonregular COPY input')
            data=path.read_bytes()
            require(data == git(root,'show',head+':'+member), 'uncommitted packaged bytes')
            inputs[member]=hashlib.sha256(data).hexdigest()
    # License and font bytes (D-R3, 20261224): the project license comes from the structural
    # baseline; the fork's Traditional-Chinese license and font bytes come from the fork
    # private base, which the upstream baseline does not carry.
    licenses = {'screen_manager/app/fonts/NotoSansTC-OFL.txt': 'fonts/NotoSansTC-OFL.txt',
                'screen_manager/app/PROJECT_LICENSE.txt': 'LICENSE'}
    for destination, source in licenses.items():
        origin = FORK_TC_BASE if destination.endswith('NotoSansTC-OFL.txt') else BASE
        require((root/destination).read_bytes() == git(root,'show',origin+':'+source), 'packaged license mismatch')
    for member in sorted(FORK_TC_FONTS - set(FORK_TC_FONT_SHA256)):
        require((root/member).read_bytes() == git(root, 'show', FORK_TC_BASE+':'+member),
                'fork TC font bytes: '+member)
    for member, digest in sorted(FORK_TC_FONT_SHA256.items()):
        require(hashlib.sha256((root/member).read_bytes()).hexdigest() == digest,
                'fork TC rebuilt font bytes: '+member)
    for member in tracked:
        if member in licenses or member in REPAIRS or member in REVIEWED_LOCALE_REPAIRS:
            continue
        # Approved-overlay members are governed by the base-delta check above, not by
        # byte-preservation against the upstream baseline (D-R3 completion, 20261224).
        if member in FORK_TC_FONTS or member in ALLOWED or member.startswith(BUILD_OUTPUTS):
            continue
        if member.startswith(('fonts/', 'components/', 'packages/', 'web/', 'screen_manager/app/', 'screen_manager/translations/')):
            require(git(root,'rev-parse',head+':'+member) == git(root,'rev-parse',BASE+':'+member),
                    'preserved source/artifact changed: '+member)
    require('screen_manager/translations/zh-Hant.json' in inputs, 'missing served locale')
    require(any('/assets/zh-Hant-' in x and x.endswith('.js') for x in inputs), 'missing compiled zh-Hant')
    require(any('firmware_preview-' in x and x.endswith('.bin') for x in inputs), 'missing real preview')
    require('screen_manager/app/static/firmware-preview-licenses.txt' in inputs, 'preview license')
    require((root/'fonts/NotoSansTC-OFL.txt').is_file(), 'font license')
    index=(ctx/'app/static/index.html').read_text()
    for ref in re.findall(r'(?:src|href)="(\./assets/[^"]+)"', index):
        require((ctx/'app/static'/ref).is_file(), 'index missing asset '+ref)
    closure=hashlib.sha256(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return {'status':'SOURCE_ADMITTED_ONLY','commit':head,'version':VERSION,'copy_input_count':len(inputs),
            'copy_sha256':closure,'inputs':inputs,'publication_allowed':False,
            'image_build':'NOT_PROVED','no_ota_startup':'NOT_PROVED','architectures_validated':[],
            'automatic_firmware_policy':'HELD', 'firmware_source_policy':None,
            'startup_evidence_scope':'SEPARATE_SYNTHETIC_TESTS_ONLY'}

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--action', default='check')
    args=parser.parse_args()
    try:
        publication_guard(args.action)
        print(json.dumps(check(Path(__file__).resolve().parents[1],args.commit),sort_keys=True,indent=2))
    except (ValueError,subprocess.CalledProcessError) as error:
        parser.exit(1, 'REFUSED: '+str(error)+'\n')
