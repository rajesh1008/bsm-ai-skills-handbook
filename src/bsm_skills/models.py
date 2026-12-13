"""Typed records used by the movement-explanation skill. Amounts: integer CU thousands."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass(frozen=True)
class SnapshotLine:
    snapshot_date: date
    entity: str
    line_id: str
    line_name: str
    currency: str
    unit: str
    definition_version: str
    scope: str
    balance: int


@dataclass(frozen=True)
class ExtractRow:
    posting_date: date
    driver_code: str
    product_code: str
    line_id: str
    amount: int


@dataclass(frozen=True)
class EvidenceRecord:
    driver_code: str
    description: str
    line_id: str
    claimed_amount: int
    source_system: str
    owner: str
    extract_path: str
    sha256: str
    as_of_date: date
    extracted_at: datetime


@dataclass(frozen=True)
class Finding:
    driver_code: str
    rule: str
    message: str


@dataclass(frozen=True)
class BridgeLine:
    driver_code: str
    description: str
    amount: int


@dataclass
class Bridge:
    line_id: str
    opening_date: date
    closing_date: date
    opening_balance: int
    closing_balance: int
    lines: list[BridgeLine] = field(default_factory=list)

    @property
    def movement(self) -> int:
        return self.closing_balance - self.opening_balance

    @property
    def explained(self) -> int:
        return sum(b.amount for b in self.lines)

    @property
    def residual(self) -> int:
        return self.movement - self.explained
