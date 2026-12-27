from const import HEATER_MODE_BY_INDEX, OFF, STATUS_ATTR, UOM_INDEX, UOM_ONOFF
from nodes.base import ICDeviceNode


class HeaterNode(ICDeviceNode):
    id = 'icheat'

    def update_from_object(self, attrs=None, force=False):
        status = self.get_attr(STATUS_ATTR) if attrs is None else attrs.get(STATUS_ATTR)
        if status is not None:
            self.setDriver('ST', self._onoff_driver(status), uom=UOM_ONOFF, force=force)
        mode = self.get_attr('MODE') if attrs is None else attrs.get('MODE')
        if mode is not None:
            from node_funcs import heater_mode_key
            idx = HEATER_MODE_INDEX.get(heater_mode_key(mode), 0)
            self.setDriver('GV0', idx, uom=UOM_INDEX, force=force)

    def set_mode(self, command=None):
        if command is None:
            command = {}
        try:
            idx = int(command.get('value', self.getDriver('GV0')))
        except (TypeError, ValueError):
            idx = 0
        mode = HEATER_MODE_BY_INDEX.get(idx, 'off')
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_heater_mode
            self.run_async(set_heater_mode(self.controller.bridge.controller, self.objnam, mode))
        self.refresh_from_object(force=True)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_ONOFF},
        {'driver': 'GV0', 'value': 0, 'uom': UOM_INDEX},
    ]
    commands = {
        **ICDeviceNode.commands,
        'SET_MODE': set_mode,
    }
