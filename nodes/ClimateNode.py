from const import (
    CLIMATE_PRESET_INDEX,
    COOL_ATTR,
    HITMP_ATTR,
    OFF,
    ON,
    STATUS_ATTR,
    UOM_INDEX,
    UOM_ONOFF,
    UOM_TEMP_F,
)
from nodes.base import ICDeviceNode


class ClimateNode(ICDeviceNode):
    id = 'icclimate'

    def update_from_object(self, attrs=None, force=False):
        def val(key):
            if attrs is not None:
                return attrs.get(key)
            return self.get_attr(key)

        status = val(STATUS_ATTR)
        if status is not None:
            self.setDriver('ST', self._onoff_driver(status), uom=UOM_ONOFF, force=force)
        hitmp = val(HITMP_ATTR)
        if hitmp is not None:
            self.setDriver('CLITEMP', self._temp_driver(hitmp), uom=UOM_TEMP_F, force=force)
        cool = val(COOL_ATTR)
        if cool is not None:
            preset = 'cool' if str(cool).upper() in ('ON', '1', 'TRUE', 'COOL') else 'heat'
            self.setDriver('GV0', CLIMATE_PRESET_INDEX.get(preset, 1), uom=UOM_INDEX, force=force)

    def set_mode(self, command=None):
        if command is None:
            command = {}
        try:
            idx = int(command.get('value', self.getDriver('GV0')))
        except (TypeError, ValueError):
            idx = 1
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_climate_preset, set_climate_temperature
            ic = self.controller.bridge.controller
            self.run_async(set_climate_preset(ic, self.objnam, idx))
        self.refresh_from_object(force=True)

    def set_temp(self, command=None):
        if command is None:
            command = {}
        try:
            temp = float(command.get('value', self.getDriver('CLITEMP')))
        except (TypeError, ValueError):
            return
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_climate_temperature
            self.run_async(
                set_climate_temperature(self.controller.bridge.controller, self.objnam, temp)
            )
        self.refresh_from_object(force=True)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_ONOFF},
        {'driver': 'CLITEMP', 'value': 0, 'uom': UOM_TEMP_F},
        {'driver': 'GV0', 'value': 1, 'uom': UOM_INDEX},
    ]
    commands = {
        **ICDeviceNode.commands,
        'SET_MODE': set_mode,
        'SET_TEMP': set_temp,
    }
