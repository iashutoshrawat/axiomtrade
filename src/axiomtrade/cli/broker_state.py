from __future__ import annotations

from pathlib import Path

from axiomtrade.broker.contracts import BrokerClient
from axiomtrade.storage.json_store import JsonSnapshotStore


def run_fetch_and_store(client: BrokerClient, output_dir: Path) -> Path:
    snapshot = client.fetch_state()
    store = JsonSnapshotStore(output_dir)
    return store.save(snapshot)
