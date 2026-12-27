"""Thin wrapper around pyintellicenter for PG3 sync/async bridging."""

from __future__ import annotations

import logging
from typing import Callable

from pyintellicenter import (
    ICConnectionError,
    ICConnectionHandler,
    ICModelController,
    ICTimeoutError,
    PoolModel,
)
from pyintellicenter.exceptions import ICError

from const import DEFAULT_ATTRIBUTES_MAP

LOGGER = logging.getLogger(__name__)

UpdateCallback = Callable[[dict], None]
ConnectionCallback = Callable[[bool], None]


class _BridgeConnectionHandler(ICConnectionHandler):
    """Forwards pyintellicenter lifecycle events to plugin callbacks."""

    def __init__(self, bridge: 'IntelliCenterBridge', controller, reconnect_delay: int):
        super().__init__(controller, time_between_reconnects=reconnect_delay)
        self._bridge = bridge

    def on_started(self, controller) -> None:
        LOGGER.info('IntelliCenter connection started')

    def on_reconnected(self, controller) -> None:
        LOGGER.info('Reconnected to IntelliCenter')
        self._bridge._connected = True
        if self._bridge._on_connection:
            self._bridge._on_connection(True)

    def on_disconnected(self, controller, exc: Exception | None) -> None:
        self._bridge._connected = False
        if exc:
            LOGGER.warning('Disconnected from IntelliCenter: %s', exc)
        else:
            LOGGER.info('Disconnected from IntelliCenter')
        if self._bridge._on_connection:
            self._bridge._on_connection(False)

    def on_updated(self, controller, updates: dict) -> None:
        if self._bridge._on_updated and updates:
            self._bridge._on_updated(updates)


class IntelliCenterBridge:
    """Owns ICModelController + ICConnectionHandler for one IntelliCenter panel."""

    def __init__(self):
        self._model: PoolModel | None = None
        self._controller: ICModelController | None = None
        self._handler: _BridgeConnectionHandler | None = None
        self._on_updated: UpdateCallback | None = None
        self._on_connection: ConnectionCallback | None = None
        self._connected = False

    def set_on_updated(self, callback: UpdateCallback | None) -> None:
        self._on_updated = callback

    def set_on_connection(self, callback: ConnectionCallback | None) -> None:
        self._on_connection = callback

    @property
    def controller(self) -> ICModelController | None:
        return self._controller

    @property
    def model(self) -> PoolModel | None:
        return self._model

    @property
    def connected(self) -> bool:
        return self._connected

    async def start(
        self,
        host: str,
        transport: str = 'tcp',
        keepalive_interval: int = 90,
        reconnect_delay: int = 30,
    ) -> None:
        await self.stop()
        self._model = PoolModel(DEFAULT_ATTRIBUTES_MAP)
        self._controller = ICModelController(
            host,
            self._model,
            keepalive_interval=keepalive_interval,
            transport=transport,
        )
        self._handler = _BridgeConnectionHandler(
            self, self._controller, reconnect_delay=reconnect_delay
        )
        await self._handler.start()
        self._connected = True
        if self._on_connection:
            self._on_connection(True)

    async def stop(self) -> None:
        self._connected = False
        if self._handler is not None:
            try:
                await self._handler.astop()
            except Exception:
                LOGGER.exception('Error stopping IntelliCenter handler')
            self._handler = None
        self._controller = None
        self._model = None

    @staticmethod
    def map_exception(exc: Exception) -> tuple[str, int]:
        """Return (notice message, ERR index)."""
        if isinstance(exc, ICTimeoutError):
            return f'IntelliCenter request timed out: {exc}', 3
        if isinstance(exc, ICConnectionError):
            return f'IntelliCenter connection failed: {exc}', 2
        if isinstance(exc, ICError):
            return f'IntelliCenter error: {exc}', 1
        return f'Unexpected IntelliCenter error: {exc}', 1
