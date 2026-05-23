from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from axiomtrade.domain.models import BrokerStateSnapshot


def _to_jsonable(value: Any) -> Any:
    if is_dataclass(value):
        return {key: _to_jsonable(val) for key, val in asdict(value).items()}
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, list):
        return [_to_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {key: _to_jsonable(val) for key, val in value.items()}
    return value


class JsonSnapshotStore:
    def __init__(self, root: Path) -> None:
        self.root = root

    def save(self, snapshot: BrokerStateSnapshot) -> Path:
        timestamp = snapshot.captured_at.strftime("%Y%m%dT%H%M%SZ")
        account_dir = self.root / snapshot.account.account_id
        account_dir.mkdir(parents=True, exist_ok=True)
        output_path = account_dir / f"{timestamp}.json"
        output_path.write_text(
            json.dumps(_to_jsonable(snapshot), indent=2, sort_keys=True),
            encoding="utf-8",
        )
        return output_path
