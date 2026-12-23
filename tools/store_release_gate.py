#!/usr/bin/env python3
"""Fail-closed private candidate source admission. Does not admit publication or startup."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

BASE = '628f8a4137c3e0d019b2f8a54604755fbb3a6ffd'
OFFICIAL = 'f4f30b3d0f4e85e82401521c24e67c83370490bd'
FORK = '7fedd8509aa0a653bdfe4542b7ec194c8eff7d22'
PREDECESSOR = 'eb12fe7bc6b163a5e6c70269ff48a7b05d1bd7f6'
VERSION = '0.4.124.2'
URL = 'https://github.com/LuLiPang/homeassistant_espscreen'
IMAGE = 'ghcr.io/lulipang/tessera-screen-manager-zh-hant'
ALLOWED = {'repository.yaml', 'screen_manager/config.yaml', 'screen_manager/Dockerfile',
           'tools/store_release_gate.py', 'tools/build_store_candidate.sh',
           'tests/test_store_release_gate.py', 'docs/PRIVATE_STORE_RELEASE.md',
           'release/private-store-provenance.json', 'screen_manager/app/fonts/NotoSansTC-OFL.txt',
           'screen_manager/app/PROJECT_LICENSE.txt', 'tests/test_store_source_policy.py',
           'docs/BUILDS.md', 'docs/RELEASING.md'}
REPAIRS = {'screen_manager/app/'+name for name in
           ('core.py', 'firmware.py', 'plugins.py', 'server.py', 'updates.py', 'store_policy.py')}
# Owner-approved 20261223 locale repair (0.4.124.2): eight Simplified-character
# strings corrected in the served locale and mirrored in its compiled web bundle.
# The bundle filename embeds a content hash; a future full web rebuild regenerates
# it, so update this set to the new filename when that happens.
REVIEWED_LOCALE_REPAIRS = {'screen_manager/translations/zh-Hant.json',
                           'screen_manager/app/static/assets/zh-Hant-CPxqcQ_e.js'}
WORKFLOWS = ('build-cache.yml', 'ci.yml', 'docker.yml', 'ha-source.yml', 'preview.yml')
ALLOWED |= REPAIRS | REVIEWED_LOCALE_REPAIRS | {'.github/'+directory+'/'+name for directory in
                     ('workflows', 'workflows-disabled') for name in WORKFLOWS}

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
    require(constants.get('MANAGER_VERSION') == '0.4.124'
            and constants.get('MANAGER_COMMIT') == OFFICIAL, 'Manager provenance policy')
    require('FIRMWARE_POLICY' in constants and constants['FIRMWARE_POLICY'] is None,
            'unapproved firmware policy')
    active = root/'.github/workflows'
    require(not any(active.glob('*.yml')) and not any(active.glob('*.yaml')),
            'inherited Actions still discoverable')
    kept = root/'.github/workflows-disabled'
    require({p.name for p in kept.iterdir()} == set(WORKFLOWS), 'retained workflow inventory')
    for name in WORKFLOWS:
        require((kept/name).read_bytes() == git(root, 'show', PREDECESSOR+':.github/workflows/'+name),
                'retained workflow provenance bytes: '+name)

def check(root, expected):
    root = Path(root).resolve()
    require(re.fullmatch('[0-9a-f]{40}', expected), 'exact commit required')
    head = git(root, 'rev-parse', 'HEAD').decode().strip()
    require(head == expected, 'candidate commit mismatch')
    require(not git(root, 'status', '--porcelain', '--untracked-files=all'), 'candidate not clean')
    require(git(root, 'merge-base', '--is-ancestor', BASE, head) == b'', 'base ancestry')
    git(root, 'merge-base', '--is-ancestor', PREDECESSOR, head)
    check_distribution(root)
    changed = set(git(root, 'diff', '--name-only', BASE, head).decode().splitlines())
    require(changed <= ALLOWED, 'unapproved base delta: '+str(sorted(changed-ALLOWED)))
    require(git(root, 'rev-parse', 'refs/private/official-04124').decode().strip() == OFFICIAL, 'official provenance ref')
    require(git(root, 'rev-parse', 'refs/private/fork-main').decode().strip() == FORK, 'fork provenance ref')
    git(root, 'merge-base', '--is-ancestor', FORK, OFFICIAL)
    official = git(root, 'show', OFFICIAL+':screen_manager/config.yaml').decode()
    require('version: "0.4.124"' in official, 'official manifest version')
    require(git(root, 'rev-parse', 'refs/tags/screens-v0.4.124').decode().strip() == OFFICIAL, 'official tag identity')
    provenance = json.loads((root/'release/private-store-provenance.json').read_text())
    require(provenance['base'] == BASE and provenance['official_commit'] == OFFICIAL
            and provenance['fork_default_commit'] == FORK and provenance['publication_allowed'] is False
            and provenance['official_tag'] == 'screens-v0.4.124'
            and provenance['official_version'] == '0.4.124'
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
    # These already-rebuilt assets must remain byte-identical to the approved private base.
    licenses = {'screen_manager/app/fonts/NotoSansTC-OFL.txt': 'fonts/NotoSansTC-OFL.txt',
                'screen_manager/app/PROJECT_LICENSE.txt': 'LICENSE'}
    for destination, source in licenses.items():
        require((root/destination).read_bytes() == git(root,'show',BASE+':'+source), 'packaged license mismatch')
    for member in tracked:
        if member in licenses or member in REPAIRS or member in REVIEWED_LOCALE_REPAIRS:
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
