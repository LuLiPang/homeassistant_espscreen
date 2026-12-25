"""Private Store distribution policy, not an upstream firmware release selector.

No environment variable, Supervisor slug or Store revision grants firmware source
approval. Changing this source policy requires separate review and acceptance.
"""
STORE_VERSION = '0.4.129.1'
MANAGER_VERSION = '0.4.129'
MANAGER_COMMIT = '6a697c527905ba9a00996166535f1c6f34edc43c'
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
