"""Private Store distribution policy, not an upstream firmware release selector.

No environment variable, Supervisor slug or Store revision grants firmware source
approval. Changing this source policy requires separate review and acceptance.
"""
STORE_VERSION = '0.4.124.1'
MANAGER_VERSION = '0.4.124'
MANAGER_COMMIT = 'f4f30b3d0f4e85e82401521c24e67c83370490bd'
# No approved immutable firmware repository/ref pair has been supplied.
FIRMWARE_POLICY = None


def automatic_firmware_held():
    """Hold startup ref/override restoration, resumed builds, bridge and nightly work.

    Explicit existing-profile operations are not an automatic startup grant.
    This distribution has no runtime/environment override for this hold.
    """
    return True


def require_firmware_policy():
    """Refuse new firmware preparation until a separately reviewed source policy exists."""
    raise ValueError('No approved immutable firmware source policy for this Store distribution')
