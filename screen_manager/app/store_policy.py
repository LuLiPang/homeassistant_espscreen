"""Private Store distribution policy, not an upstream firmware release selector.

No environment variable, Supervisor slug or Store revision grants firmware source
approval. Changing this source policy requires separate review and acceptance.
Approved 20261225 (review: tessera-ota-20261225/FIRMWARE-POLICY-REVIEW.zh-TW.md,
decision: approve policy, allow new installations; automatic work stays held).
"""
STORE_VERSION = '0.4.140.2'
MANAGER_VERSION = '0.4.140'
MANAGER_COMMIT = '2408744171451e6cf2cbe0fdc2e9538f4c84bfba'
# Approved immutable firmware repository/ref pair (separately reviewed 20261225).
FIRMWARE_POLICY = {
    'repository': 'https://github.com/LuLiPang/homeassistant_espscreen',
    'ref': 'screens-v0.4.135.1',
    'commit': 'b35aebcf3e53b69bc5fcd563308c1d52f0fca441',
}


def automatic_firmware_held():
    """Hold startup ref/override restoration, resumed builds, bridge and nightly work.

    Explicit existing-profile operations are not an automatic startup grant.
    This distribution has no runtime/environment override for this hold.
    New installations are allowed under the approved FIRMWARE_POLICY (20261225);
    lifting this hold requires a separate re-certification round.
    """
    return True


def require_firmware_policy():
    """Return the approved immutable firmware source policy."""
    if FIRMWARE_POLICY is None:
        raise ValueError('No approved immutable firmware source policy for this Store distribution')
    return FIRMWARE_POLICY
