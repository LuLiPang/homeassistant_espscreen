# Private Traditional Chinese Store candidate — SPEC correction

Not published or approved for installation. Store URL, esp_screen_manager slug,
image name and aarch64/amd64 declarations remain unchanged. Neither architecture
has image acceptance. 0.4.124.1 is a proposed Store/display revision, not an
upstream firmware release and not a native Supervisor version-ordering proof.

## Independent identities and held firmware work

`app/store_policy.py` fixes Manager source provenance to official Manager 0.4.124,
commit f4f30b3d0f4e85e82401521c24e67c83370490bd. This source identity is not a newly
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
