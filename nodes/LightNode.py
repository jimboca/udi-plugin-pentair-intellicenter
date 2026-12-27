from const import (
    LIGHT_EFFECT_BY_INDEX,
    LIGHT_EFFECT_INDEX,
    OFF,
    STATUS_ATTR,
    USE_ATTR,
    UOM_INDEX,
    UOM_ONOFF,
)
from nodes.base import ICDeviceNode


class LightNode(ICDeviceNode):
    id = 'iclight'

    def update_from_object(self, attrs=None, force=False):
        status = self.get_attr(STATUS_ATTR) if attrs is None else attrs.get(STATUS_ATTR)
        if status is not None:
            self.setDriver('ST', self._onoff_driver(status), uom=UOM_ONOFF, force=force)
        effect = self.get_attr(USE_ATTR) if attrs is None else attrs.get(USE_ATTR)
        if effect is not None:
            idx = LIGHT_EFFECT_INDEX.get(str(effect).upper(), 0)
            self.setDriver('GV0', idx, uom=UOM_INDEX, force=force)

    def set_effect(self, command=None):
        if command is None:
            command = {}
        try:
            idx = int(command.get('value', self.getDriver('GV0')))
        except (TypeError, ValueError):
            idx = 0
        effect = LIGHT_EFFECT_BY_INDEX.get(idx, 'PARTY')
        if self.controller.bridge and self.controller.bridge.controller:
            self.run_async(
                self.controller.bridge.controller.set_light_effect(self.objnam, effect)
            )
        self.refresh_from_object(force=True)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_ONOFF},
        {'driver': 'GV0', 'value': 0, 'uom': UOM_INDEX},
    ]
    commands = {
        **ICDeviceNode.commands,
        'DON': ICDeviceNode.cmd_on,
        'DOF': ICDeviceNode.cmd_off,
        'SET_EFFECT': set_effect,
    }
