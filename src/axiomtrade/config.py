from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _env_flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(slots=True)
class BrokerConnectionConfig:
    host: str = "127.0.0.1"
    port: int = 4001
    client_id: int = 7
    account: str | None = None
    timeout_seconds: float = 4.0
    readonly: bool = True

    @classmethod
    def from_env(cls) -> "BrokerConnectionConfig":
        account = os.getenv("IB_ACCOUNT")
        return cls(
            host=os.getenv("IB_HOST", "127.0.0.1"),
            port=int(os.getenv("IB_PORT", "4001")),
            client_id=int(os.getenv("IB_CLIENT_ID", "7")),
            account=account if account else None,
            timeout_seconds=float(os.getenv("IB_TIMEOUT_SECONDS", "4")),
            readonly=_env_flag("IB_READONLY", default=True),
        )


def data_dir_from_env() -> Path:
    return Path(os.getenv("AXIOMTRADE_DATA_DIR", "data"))
