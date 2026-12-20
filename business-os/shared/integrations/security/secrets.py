import os
from pathlib import Path
from typing import Optional

class SecretValue:
    """Wrapper for secret values that redacts them in string representations."""
    
    def __init__(self, value: str):
        self._value = value
    
    def __repr__(self) -> str:
        return "<REDACTED>"
    
    def __str__(self) -> str:
        return "<REDACTED>"
    
    def reveal(self) -> str:
        """Reveal the actual secret value."""
        return self._value

def load_secret(
    name: str, 
    *, 
    required: bool = True, 
    secrets_dir: str = "/run/secrets"
) -> Optional[SecretValue]:
    """Load a secret from file or environment variable.
    
    Checks {secrets_dir}/{name} first (rejecting path separators/..), strips
    trailing whitespace/newlines, falls back to os.environ.get(name).
    Never logs secret values.
    
    Raises KeyError if required=True and missing/blank.
    Returns None if required=False and missing/blank.
    """
    # Validate secret name
    if not name or not name.strip() or ".." in name or "/" in name or "\\" in name:
        raise ValueError("Secret name contains invalid characters")

    secret_path = Path(secrets_dir) / name
    value = ""

    # Check file first
    if secret_path.exists() and secret_path.is_file():
        try:
            with open(secret_path, "r", encoding="utf-8") as f:
                value = f.read().rstrip("\n\r")
        except OSError:
            value = ""

    if not value.strip():
        value = os.environ.get(name, "")

    if not value or not value.strip():
        if required:
            raise KeyError(f"Required secret '{name}' not found")
        return None

    return SecretValue(value)