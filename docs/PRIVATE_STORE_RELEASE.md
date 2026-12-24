# Private Traditional Chinese Store candidate — SPEC correction

Not published or approved for installation. Store URL, esp_screen_manager slug,
image name and aarch64/amd64 declarations remain unchanged. Neither architecture
has image acceptance. 0.4.124.1 is a proposed Store/display revision, not an
upstream firmware release and not a native Supervisor version-ordering proof.

## Independent identities and held firmware work

`app/store_policy.py` fixes Manager source provenance to official Manager 0.4.127,
commit 3e48ff736c33a559fa1f80bb81fb7804f2db7698. This source identity is not a newly
approved firmware repository/ref pair. `core.set_version` retains the four-part
Store/display revision, while `release_ref()` and `ref()` select no new firmware.
Neither Supervisor slug nor SCREEN_CHANNEL/GITHUB_REF can grant a firmware policy.
No immutable firmware policy was supplied; New screen/installation YAML and bridge
preparation refuse before profile writes. No invented tag or mutable-main fallback
is substituted. Existing profile refs and GITHUB_REF are not migration targets.

The distribution's source-fixed automatic hold precedes follow_release's profile
inventory/Override YAML restoration, plugin settle/resume/offline retry, and nightly
or pending bridge launch. The normal create_app callback does not enroll plugin
resume. Automatic updater admission also refuses directly. Existing pending states
are preserved, not marked failed/consumed or silently retried. There is no runtime
or environment opt-out in this candidate; any change needs separate policy review.

Explicit existing-profile operations are not globally disabled: explicit update
queue admission and the existing Firmware.start route remain available. Its
channel-based ref rewrite is held. Such operations still need their own operator
approval and runtime/compiler/firmware acceptance; tests stub native execution.
Existing explicit builds retain upstream dependency-resolution code, including
IDF-constraints fallback, and are not certified immutable/offline by this change.

## Synthetic evidence versus full startup acceptance

`tests/test_store_source_policy.py` exercises real server.main and real create_app
against finite synthetic profile/plugin/pending bridge data. Session/HA transport,
listener/AppRunner lifetime, long-lived gather, Manager construction and unrelated
startup callbacks are substituted; the actual plugin startup callback is executed.
Compile/upload/native process, socket bind/connect are forbidden in that fixture.
Exact profile CRLF/ref/GITHUB_REF bytes, missing override and pending-state files are
read back, with zero firmware queue calls. A separate synthetic explicit build
substitutes only native run and checks retained profile bytes. These are scoped
source/runtime-owner checks, not an image boot, real service startup, complete
no-network audit or whole-program no-OTA proof. No full startup acceptance claimed.

## Packaging gate and retained Actions

Run `python3 -B tools/store_release_gate.py --commit EXACT_COMMIT` on the clean exact
candidate with retained private official/Fork refs and predecessor objects.
The gate rebinds all COPY filesystem/committed inputs, including Git-ignored extras,
checks preserved generated/static/WASM/font/locale bytes against the rebuilt base,
checks separate Manager/policy metadata and byte-preserved disabled workflows, and
still refuses publication. Only named reviewed app repair files escape the old
whole-app byte-preservation rule; every other generated/source path is retained.
No frontend/WASM/font rebuild is needed for this backend-only repair; no fresh
browser/preview/image/native compatibility acceptance is asserted.

All five inherited workflows are moved byte-for-byte from `.github/workflows/`
to `.github/workflows-disabled/`: build-cache, ci, docker, ha-source, preview.
No inherited Actions YAML remains in GitHub's workflow discovery directory.
Original repository/package-writing and native-build code is kept as provenance,
not used as a Fork release mechanism. This is local source neutralization, not a
GitHub Actions settings change; restoring any workflow needs independent approval.
Historical upstream release tooling/docs remain provenance, not publication grant.

The retained build recipe is unchanged: invoke only with a separately authorized,
already available isolated local builder. It uses an ambient Docker endpoint;
endpoint isolation is a precondition, not enforced by the script. Do not run it on
an unreviewed endpoint or install a builder under this source-only grant.

Image/health/Ingress, immutable context execution, platform digests/anonymous pulls,
native version ordering, HAOS same-ID install/upgrade/rollback, migration, physical
panel acceptance and independent SPEC/QUALITY remain separate blocked gates.

## 0.4.124.2 locale revision (20261223)

Owner instruction: correct Simplified-character strings in the product translation,
bump the Store revision and re-release. Eight Simplified-character strings were
corrected in screen_manager/translations/zh-Hant.json: 别→別, 连→連, 发→發, 终→終,
绪→緒 x4. Shared trad/simp characters such as 台 are preserved per owner rule.
The committed compiled bundle app/static/assets/zh-Hant-CPxqcQ_e.js carries the same
strings (the vite translations() plugin generates it from the same JSON outside web/);
the same eight characters were corrected there in place. A future full npm run build
regenerates that chunk from the fixed JSON and renames it by content hash.

Store revision 0.4.124.1 became 0.4.124.2 in config.yaml, store_policy.py, the gate
constant, tests, the build script and provenance store_version. The gate gained
REVIEWED_LOCALE_REPAIRS covering the two locale files. Images for this revision are
surgical updates of the published 0.4.124.1 candidates (base recorded in image
labels); no frontend, WASM or font rebuild is otherwise asserted. Release and Fork
main switch evidence: round directory tessera-04122-locale-release-20261223.

0.4.124.3 (20261223): one further Simplified-context character in the served
zh-Hant translation: "以后再說" -> "以後再說" (zh-Hant.json and the compiled
bundle chunk; single-character surgical patch, position-diff verified). The
gate's REVIEWED_LOCALE_REPAIRS set (added for 0.4.124.2) already covers both
files. Images are surgical updates of the published 0.4.124.2 candidates (base
recorded in image labels). Release and fork main switch evidence: round
directory tessera-04123-locale-fix-20261223.

## 0.4.127.1 merge revision (20261224)

0.4.127.1 (20261224): C-round three-way merge rebuild. Upstream 0.4.127 (screens-v0.4.127,
commit 3e48ff736c33a559fa1f80bb81fb7804f2db7698) merged with the fork overlay on the fcd31fc
import-snapshot tree as the merge base (eb12fe7 is unreachable on GitHub). The store policy
constants re-anchored in store_policy.py, the gate, the build script, the policy tests and this
document. The 0.4.124-era flat-module store-policy hooks re-anchored onto the 0.4.127 structure:
core/release.py keeps the four-part Store version regex and selects no firmware release or ref;
core/installation.py, firmware/edits.py, firmware/bridge.py, firmware/jobs.py, plugins/building.py,
routes/plugins.py and updates.py carry the same holds at their 0.4.127 sites. zh-Hant.json gained
the 0.4.127 keys (+230 added, 17 re-rendered, 52 removed) and the web bundle was regenerated;
the gate's REVIEWED_LOCALE_REPAIRS bundle filename re-anchors to zh-Hant-D_MQnHaf.js (the 0.4.127.1 build).
release_metadata_sha256 is recomputed as the SHA-256 of this file's canonical JSON (sort_keys,
compact separators) excluding the field itself; the 0.4.124.x-era scheme was not recorded in the
tree. The real gate stays environment-blocked for this candidate: the workspace tree has no git
objects, and the refs/private and tag checks need a repo-backed round. Round directory
tessera-04127-merge-20261224.

Repo-backed gate round (20261224, owner-adjudicated D-R1 through D-R5): the candidate was
committed in a local gate repo (clone of the private repo; upstream tag screens-v0.4.127
partial-fetched with blob:none at depth 650) as a merge commit with parents e9832be (fork
0.4.124.3) and 3e48ff73 (upstream 0.4.127). The gate model re-anchored with it: BASE is now
the upstream 0.4.127 structural baseline (the fork delta over it is the ALLOWED overlay);
the 0.4.124-era private base 628f8a4 is recorded as provenance private_base and remains the
byte source for the fork's seven Traditional-Chinese font files (FORK_TC_FONTS) and the TC
OFL license; PREDECESSOR is now official 0.4.124 (f4f30b3), the release whose five workflow
bytes are retained byte-for-byte (the former eb12fe7 import commit is unreachable); editor
build outputs (static/assets, index.html, drawer.json) are excluded from base-delta and
preserved-byte checks and are guaranteed by rebuild evidence plus presence/reference checks;
ALLOWED gained tools/make_han_faces.py, web/wasm/test_traditional_chinese.mjs and
screen_manager/CHANGELOG.md. The fork identity overlay was completed before the gate run:
the Dockerfile carries the OCI source/revision label layer (ARG SOURCE_REVISION), repository.yaml
carries the fork name/URL/maintainer, and CHANGELOG.md carries the 0.4.127.1 store-revision
section. Provenance base and source_predecessor re-anchored accordingly (new fields
private_base and fork_tc_font_source); release_metadata_sha256 recomputed under the canonical
JSON scheme above. The private repo itself stays read-only; the gate repo is a local
verification facility, and no push, GHCR change, image build, OTA or configure is part of it.
