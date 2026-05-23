from __future__ import annotations

from abc import ABC, abstractmethod

from axiomtrade.domain.models import BrokerStateSnapshot


class BrokerClient(ABC):
    @abstractmethod
    def fetch_state(self) -> BrokerStateSnapshot:
        """Fetch a complete normalized broker snapshot."""
