from const import (
    HITMP_ATTR,
    HTMODE_ATTR,
    LSTTMP_ATTR,
    LOTMP_ATTR,
    MODE_ATTR,
    OFF,
    ON,
    STATUS_ATTR,
    UOM_INDEX,
    UOM_ONOFF,
    UOM_TEMP_F,
    HEATER_MODE_INDEX,
)
from nodes.base import ICDeviceNode


class BodyNode(ICDeviceNode):
    id = 'icbody'

    def __init__(self, controller, primary, address, name, pool_obj):
        super().__init__(controller, primary, address, name, pool_obj)
        self.circuit_objnam = None

    def _set_onoff(self, turn_on: bool):
        if self.controller.bridge is None or self.controller.bridge.controller is None:
            return
        ic = self.controller.bridge.controller
        target = self.circuit_objnam or self.objnam
        self.run_async(ic.set_circuit_state(target, turn_on))
        self.refresh_from_object(force=True)

    def update_from_object(self, attrs=None, force=False):
        def val(key):
            if attrs is not None:
                return attrs.get(key)
            return self.get_attr(key)

        status = val(STATUS_ATTR)
        if status is not None:
            self.setDriver('ST', self._onoff_driver(status), uom=UOM_ONOFF, force=force)
        lsttmp = val(LSTTMP_ATTR)
        if lsttmp is not None:
            self.setDriver('GV0', self._temp_driver(lsttmp), uom=UOM_TEMP_F, force=force)
        hitmp = val(HITMP_ATTR)
        if hitmp is not None:
            self.setDriver('GV3', self._temp_driver(hitmp), uom=UOM_TEMP_F, force=force)
        lotmp = val(LOTMP_ATTR)
        if lotmp is not None:
            self.setDriver('CLITEMP', self._temp_driver(lotmp), uom=UOM_TEMP_F, force=force)
            self.setDriver('GV1', self._temp_driver(lotmp), uom=UOM_TEMP_F, force=force)
        mode = val(MODE_ATTR) or val(HTMODE_ATTR)
        if mode is not None:
            from node_funcs import heater_mode_key
            idx = HEATER_MODE_INDEX.get(heater_mode_key(mode), 0)
            self.setDriver('GV2', idx, uom=UOM_INDEX, force=force)

    def set_heat(self, command=None):
        if command is None:
            command = {}
        try:
            idx = int(command.get('value', self.getDriver('GV2')))
        except (TypeError, ValueError):
            idx = 0
        from const import HEATER_MODE_BY_INDEX
        mode = HEATER_MODE_BY_INDEX.get(idx, 'off')
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_body_heat_mode
            self.run_async(set_body_heat_mode(self.controller.bridge.controller, self.objnam, mode))
        self.refresh_from_object(force=True)

    def set_temp(self, command=None):
        if command is None:
            command = {}
        try:
            temp = float(command.get('value', self.getDriver('CLITEMP')))
        except (TypeError, ValueError):
            return
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_body_heating_setpoint
            self.run_async(
                set_body_heating_setpoint(self.controller.bridge.controller, self.objnam, temp)
            )
        self.refresh_from_object(force=True)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_ONOFF},
        {'driver': 'GV0', 'value': 0, 'uom': UOM_TEMP_F},
        {'driver': 'CLITEMP', 'value': 0, 'uom': UOM_TEMP_F},
        {'driver': 'GV1', 'value': 0, 'uom': UOM_TEMP_F},
        {'driver': 'GV2', 'value': 0, 'uom': UOM_INDEX},
    ]
    commands = {
        **ICDeviceNode.commands,
        'DON': ICDeviceNode.cmd_on,
        'DOF': ICDeviceNode.cmd_off,
        'SET_HEAT': set_heat,
        'SET_TEMP': set_temp,
    }
