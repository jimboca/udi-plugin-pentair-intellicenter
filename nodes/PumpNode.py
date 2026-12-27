from const import (
    GPM_ATTR,
    OFF,
    PWR_ATTR,
    RPM_ATTR,
    STATUS_ATTR,
    UOM_GPM,
    UOM_ONOFF,
    UOM_RPM,
    UOM_WATTS,
)
from nodes.base import ICDeviceNode


class PumpNode(ICDeviceNode):
    id = 'icpump'

    def update_from_object(self, attrs=None, force=False):
        def val(key):
            if attrs is not None:
                return attrs.get(key)
            return self.get_attr(key)

        status = val(STATUS_ATTR)
        if status is not None:
            self.setDriver('ST', self._onoff_driver(status), uom=UOM_ONOFF, force=force)
        pwr = val(PWR_ATTR)
        if pwr is not None:
            self.setDriver('CPW', self._temp_driver(pwr), uom=UOM_WATTS, force=force)
        rpm = val(RPM_ATTR)
        if rpm is not None:
            self.setDriver('GV0', self._temp_driver(rpm), uom=UOM_RPM, force=force)
        gpm = val(GPM_ATTR)
        if gpm is not None:
            self.setDriver('GV1', self._temp_driver(gpm), uom=UOM_GPM, force=force)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_ONOFF},
        {'driver': 'CPW', 'value': 0, 'uom': UOM_WATTS},
        {'driver': 'GV0', 'value': 0, 'uom': UOM_RPM},
        {'driver': 'GV1', 'value': 0, 'uom': UOM_GPM},
    ]
