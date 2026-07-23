"""Core offline wallet inspection logic.

All inputs are plain mappings so the checker can run without network access,
key material, or third-party dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Mapping, Optional, Sequence


@dataclass(frozen=True)
class RiskFlag:
    code: str
    severity: str
    detail: str


@dataclass
class AccountReport:
    address: str
