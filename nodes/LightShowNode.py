from const import OFF, ON, STATUS_ATTR, UOM_INDEX, UOM_ONOFF
from nodes.base import ICDeviceNode


class LightShowNode(ICDeviceNode):
    id = 'icshow'

    def update_from_object(self, attrs=None, force=False):
        status = self.get_attr(STATUS_ATTR) if attrs is None else attrs.get(STATUS_ATTR)
        if status is not None:
            self.setDriver('ST', self._onoff_driver(status), uom=UOM_ONOFF, force=force)

    def set_show(self, command=None):
        self.cmd_on(command)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_ONOFF},
        {'driver': 'GV0', 'value': 0, 'uom': UOM_INDEX},
    ]
    commands = {
        **ICDeviceNode.commands,
        'DON': ICDeviceNode.cmd_on,
        'DOF': ICDeviceNode.cmd_off,
        'SET_SHOW': set_show,
    }
