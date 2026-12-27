from const import OFF, ON, STATUS_ATTR, UOM_INDEX, UOM_ONOFF
from nodes.base import ICDeviceNode
from nodes.factory import is_all_lights_circuit


class CircuitNode(ICDeviceNode):
    id = 'iccirc'

    def update_from_object(self, attrs=None, force=False):
        if is_all_lights_circuit(self.pool_obj):
            # Built-in All Lights objects report STATUS=PERMIT, not a lasting On/Off.
            self.setDriver('ST', OFF, uom=UOM_ONOFF, force=force)
            return
        status = self.get_attr(STATUS_ATTR) if attrs is None else attrs.get(STATUS_ATTR)
        if status is not None:
            self.setDriver('ST', self._onoff_driver(status), uom=UOM_ONOFF, force=force)

    def cmd_on(self, command=None):
        self._set_onoff(True)
        if is_all_lights_circuit(self.pool_obj):
            self.setDriver('ST', OFF, uom=UOM_ONOFF, force=True)

    def cmd_off(self, command=None):
        if is_all_lights_circuit(self.pool_obj):
            return
        self._set_onoff(False)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_ONOFF},
    ]
    commands = {
        **ICDeviceNode.commands,
        'DON': cmd_on,
        'DOF': cmd_off,
    }
