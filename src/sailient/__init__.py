"""Sailient's minimal, typed local-tooling SDK."""

from importlib.metadata import PackageNotFoundError, version

from .config import SanitizerConfig as SanitizerConfig
from .config import validate_config as validate_config
from .core import Issue as Issue
from .core import SailientError as SailientError
from .core import ValidationResult as ValidationResult
from .data import validate_data as validate_data
from .policy import validate_policy as validate_policy
from .sanitize import sanitize_file as sanitize_file

try:
    __version__ = version("sailient-public-tools")
except PackageNotFoundError:
    __version__ = "0+unknown"

__all__ = [
    "Issue",
    "SailientError",
    "SanitizerConfig",
    "ValidationResult",
    "validate_config",
    "validate_data",
    "validate_policy",
    "sanitize_file",
]
