from const import ACT_ATTR, OFF, ON, UOM_ONOFF
from node_funcs import status_is_on
from nodes.base import ICDeviceNode


class ScheduleNode(ICDeviceNode):
    id = 'icsched'

    def update_from_object(self, attrs=None, force=False):
        active = self.get_attr(ACT_ATTR) if attrs is None else attrs.get(ACT_ATTR)
        if active is not None:
            self.setDriver('ST', ON if status_is_on(active) else OFF, uom=UOM_ONOFF, force=force)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_ONOFF},
    ]
