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
    trx_balance: float
    assets: Dict[str, float] = field(default_factory=dict)
    flags: List[RiskFlag] = field(default_factory=list)
    total_usd: float = 0.0

    @property
    def risk_level(self) -> str:
        if any(flag.severity == "high" for flag in self.flags):
            return "high"
        if any(flag.severity == "medium" for flag in self.flags):
            return "medium"
        return "low"

    def to_dict(self) -> Dict[str, object]:
        return {
            "address": self.address,
            "trx_balance": round(self.trx_balance, 6),
            "assets": {k: round(v, 6) for k, v in sorted(self.assets.items())},
            "total_usd": round(self.total_usd, 2),
            "risk_level": self.risk_level,
            "flags": [
                {"code": f.code, "severity": f.severity, "detail": f.detail}
                for f in self.flags
            ],
        }


def _as_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def _normalize_assets(raw: Optional[Mapping[str, object]]) -> Dict[str, float]:
    assets: Dict[str, float] = {}
    if not raw:
        return assets
    for symbol, amount in raw.items():
        qty = _as_float(amount)
        if qty > 0:
            assets[str(symbol).upper()] = qty
    return assets


def _price_lookup(prices: Optional[Mapping[str, object]]) -> Dict[str, float]:
    table: Dict[str, float] = {"TRX": 0.0}
    if prices:
        for symbol, price in prices.items():
            table[str(symbol).upper()] = _as_float(price)
    return table


def _detect_flags(
    address: str,
    trx_balance: float,
    assets: Mapping[str, float],
    allowlist: Sequence[str],
    denylist: Sequence[str],
    min_trx: float,
) -> List[RiskFlag]:
    flags: List[RiskFlag] = []
    normalized = address.strip()
    if not normalized.startswith("T") or len(normalized) != 34:
        flags.append(
            RiskFlag(
                code="malformed_address",
                severity="high",
                detail="Address does not match the expected Tron base58 length and prefix.",
            )
        )
    if normalized in set(denylist):
        flags.append(
            RiskFlag(
                code="denylisted",
                severity="high",
                detail="Address appears on the supplied denylist.",
            )
        )
    if normalized in set(allowlist):
        flags.append(
            RiskFlag(
                code="allowlisted",
                severity="low",
                detail="Address is present on the supplied allowlist.",
            )
        )
    if trx_balance < min_trx:
        flags.append(
            RiskFlag(
                code="low_trx",
                severity="medium",
                detail=f"TRX balance {trx_balance:.6f} is below threshold {min_trx:.6f}.",
            )
        )
    if assets and trx_balance < min_trx:
        flags.append(
            RiskFlag(
                code="asset_without_gas",
                severity="medium",
                detail="Account holds assets but its TRX balance is too low for transaction fees.",
            )
        )
    if len(assets) > 25:
        flags.append(
            RiskFlag(
                code="asset_sprawl",
                severity="low",
                detail=f"Account holds {len(assets)} distinct assets.",
            )
        )
    return flags


def scan_wallet(
    address: str,
    trx_balance: object = 0.0,
    assets: Optional[Mapping[str, object]] = None,
    prices: Optional[Mapping[str, object]] = None,
    allowlist: Optional[Iterable[str]] = None,
    denylist: Optional[Iterable[str]] = None,
    min_trx: float = 1.0,
) -> AccountReport:
    """Build an offline report for a single Tron address."""
    balance = _as_float(trx_balance)
    normalized_assets = _normalize_assets(assets)
    price_table = _price_lookup(prices)
    flags = _detect_flags(
        address,
        balance,
        normalized_assets,
        list(allowlist or []),
        list(denylist or []),
        min_trx,
    )
    total = balance * price_table.get("TRX", 0.0)
    for symbol, qty in normalized_assets.items():
        total += qty * price_table.get(symbol, 0.0)
    return AccountReport(
        address=address.strip(),
        trx_balance=balance,
        assets=normalized_assets,
        flags=flags,
        total_usd=total,
    )


def scan_wallets(
    records: Iterable[Mapping[str, object]],
    prices: Optional[Mapping[str, object]] = None,
    allowlist: Optional[Iterable[str]] = None,
    denylist: Optional[Iterable[str]] = None,
    min_trx: float = 1.0,
) -> List[AccountReport]:
    """Scan a sequence of wallet mappings and return reports in input order."""
    reports: List[AccountReport] = []
    for record in records:
        reports.append(
            scan_wallet(
                address=str(record.get("address", "")),
                trx_balance=record.get("trx_balance", 0.0),
                assets=record.get("assets"),  # type: ignore[arg-type]
                prices=prices,
                allowlist=allowlist,
                denylist=denylist,
                min_trx=min_trx,
            )
        )
    return reports
