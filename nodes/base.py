"""Base class for IntelliCenter equipment IoX nodes."""

from udi_interface import LOGGER, Node

from const import ERR_OK, ERR_OFFLINE, UOM_INDEX
from node_funcs import get_valid_node_name, safe_float, safe_int, status_is_on


class ICDeviceNode(Node):
    """Common behavior for IntelliCenter child nodes."""

    objnam = None
    pool_obj = None

    def __init__(self, controller, primary, address, name, pool_obj):
        super().__init__(controller.poly, primary, address, name)
        self.controller = controller
        self.pool_obj = pool_obj
        self.objnam = getattr(pool_obj, 'objnam', address)
        self.lpfx = f'{address}:{name}'
        controller.poly.subscribe(controller.poly.START, self.handler_start, address)
        controller.poly.subscribe(controller.poly.DELETE, self.handler_delete, address)

    def handler_start(self):
        LOGGER.debug('%s: start', self.lpfx)
        self.refresh_from_object(force=True)

    def handler_delete(self, _data=None):
        LOGGER.debug('%s: delete', self.lpfx)

    def run_async(self, coro, timeout=30):
        return self.controller.run_async(coro, timeout=timeout)

    def set_err(self, code, report=True):
        self.setDriver('ERR', code, uom=UOM_INDEX, report=report, force=True)

    def mark_offline(self):
        self.set_err(ERR_OFFLINE)

    def mark_ok(self):
        self.set_err(ERR_OK)

    def get_attr(self, key, default=None):
        if self.pool_obj is None:
            return default
        try:
            value = self.pool_obj[key]
            return default if value is None else value
        except (KeyError, TypeError):
            return default

    def refresh_from_object(self, force=False):
        if not self.controller.connected:
            self.mark_offline()
            return
        self.mark_ok()
        self.update_from_object(force=force)

    def update_from_attrs(self, attrs: dict, force=False):
        if not attrs:
            return
        self.update_from_object(attrs=attrs, force=force)

    def update_from_object(self, attrs=None, force=False):
        """Subclasses override to map pool object attributes to drivers."""
        raise NotImplementedError

    def query(self, command=None):
        self.refresh_from_object(force=True)
        self.reportDrivers()

    def _set_onoff(self, turn_on: bool):
        if self.controller.bridge is None or self.controller.bridge.controller is None:
            return
        ic = self.controller.bridge.controller
        coro = ic.set_circuit_state(self.objnam, turn_on)
        self.run_async(coro)
        self.refresh_from_object(force=True)

    def cmd_on(self, command=None):
        self._set_onoff(True)

    def cmd_off(self, command=None):
        self._set_onoff(False)

    @staticmethod
    def _onoff_driver(status):
        from const import OFF, ON
        return ON if status_is_on(status) else OFF

    @staticmethod
    def _temp_driver(value):
        return safe_float(value, default=0.0, prec=1)

    @staticmethod
    def _percent_driver(value):
        return safe_int(value, default=0)

    drivers = [
        {'driver': 'ERR', 'value': ERR_OK, 'uom': UOM_INDEX},
    ]
    commands = {
        'QUERY': query,
    }
