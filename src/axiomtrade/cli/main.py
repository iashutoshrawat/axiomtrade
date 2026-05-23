from __future__ import annotations

import argparse
from pathlib import Path

from axiomtrade.broker.ib_async_client import IbAsyncBrokerClient
from axiomtrade.cli.broker_state import run_fetch_and_store
from axiomtrade.config import BrokerConnectionConfig, data_dir_from_env


def _build_parser() -> argparse.ArgumentParser:
    env_config = BrokerConnectionConfig.from_env()

    parser = argparse.ArgumentParser(
        prog="broker-state",
        description="Fetch normalized account state from IB Gateway/TWS via ib_async.",
    )
    parser.add_argument("--host", default=env_config.host)
    parser.add_argument("--port", type=int, default=env_config.port)
    parser.add_argument("--client-id", type=int, default=env_config.client_id)
    parser.add_argument("--account", default=env_config.account)
    parser.add_argument("--timeout-seconds", type=float, default=env_config.timeout_seconds)
    parser.add_argument(
        "--readonly",
        action=argparse.BooleanOptionalAction,
        default=env_config.readonly,
        help="Use IBKR readonly mode when connecting.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=data_dir_from_env() / "broker_state",
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    config = BrokerConnectionConfig(
        host=args.host,
        port=args.port,
        client_id=args.client_id,
        account=args.account,
        timeout_seconds=args.timeout_seconds,
        readonly=args.readonly,
    )
    client = IbAsyncBrokerClient(config)
    output_path = run_fetch_and_store(client, args.output_dir)
    print(output_path)
