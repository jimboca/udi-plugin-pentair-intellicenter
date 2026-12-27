from const import SOURCE_ATTR, UOM_TEMP_F
from nodes.base import ICDeviceNode


class SensorNode(ICDeviceNode):
    id = 'icsense'

    def update_from_object(self, attrs=None, force=False):
        source = self.get_attr(SOURCE_ATTR) if attrs is None else attrs.get(SOURCE_ATTR)
        if source is not None:
            self.setDriver('GV0', self._temp_driver(source), uom=UOM_TEMP_F, force=force)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'GV0', 'value': 0, 'uom': UOM_TEMP_F},
    ]
