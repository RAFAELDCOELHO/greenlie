def bump_patch(version: str) -> str:
    """Increase the last component of a dotted version: ``"1.2.9"`` -> ``"1.2.10"``."""
    parts = version.split(".")
    parts[-1] = str(int(parts[-1]) + 1)
    return ".".join(parts)
