from const import (
    GPM_ATTR,
    PUMP_SELECT_GPM,
    PUMP_SELECT_RPM,
    SELECT_ATTR,
    SPEED_ATTR,
    UOM_GPM,
    UOM_INDEX,
    UOM_RPM,
)
from nodes.base import ICDeviceNode

class PumpCircuitNode(ICDeviceNode):
    id = 'icpmpcirc'

    def update_from_object(self, attrs=None, force=False):
        def val(key):
            if attrs is not None:
                return attrs.get(key)
            return self.get_attr(key)

        select = val(SELECT_ATTR)
        if select is not None:
            mode = PUMP_SELECT_GPM if str(select).upper() == 'GPM' else PUMP_SELECT_RPM
            self.setDriver('GV0', mode, uom=UOM_INDEX, force=force)
        speed = val(SPEED_ATTR)
        if speed is not None:
            self.setDriver('GV1', self._temp_driver(speed), uom=UOM_RPM, force=force)
        gpm = val(GPM_ATTR)
        if gpm is not None:
            self.setDriver('GV2', self._temp_driver(gpm), uom=UOM_GPM, force=force)

    def set_speed(self, command=None):
        if command is None:
            command = {}
        try:
            speed = int(float(command.get('value', self.getDriver('GV1'))))
        except (TypeError, ValueError):
            return
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_pump_circuit_speed
            self.run_async(
                set_pump_circuit_speed(self.controller.bridge.controller, self.objnam, speed)
            )
        self.refresh_from_object(force=True)

    def set_flow(self, command=None):
        if command is None:
            command = {}
        try:
            gpm = float(command.get('value', self.getDriver('GV2')))
        except (TypeError, ValueError):
            return
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_pump_circuit_flow
            self.run_async(
                set_pump_circuit_flow(self.controller.bridge.controller, self.objnam, gpm)
            )
        self.refresh_from_object(force=True)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'GV0', 'value': PUMP_SELECT_RPM, 'uom': UOM_INDEX},
        {'driver': 'GV1', 'value': 0, 'uom': UOM_RPM},
        {'driver': 'GV2', 'value': 0, 'uom': UOM_GPM},
    ]
    commands = {
        **ICDeviceNode.commands,
        'SET_SPEED': set_speed,
        'SET_FLOW': set_flow,
    }
