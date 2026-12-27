from const import FREEZE_ATTR, MODE_ATTR, OFF, ON, UOM_BOOL, UOM_RAW, VACFLO_ATTR, VER_ATTR
from node_funcs import safe_int
from nodes.base import ICDeviceNode


class SystemNode(ICDeviceNode):
    id = 'icsystem'

    def update_from_object(self, attrs=None, force=False):
        def val(key):
            if attrs is not None:
                return attrs.get(key)
            return self.get_attr(key)

        vacation = val(VACFLO_ATTR)
        if vacation is not None:
            self.setDriver('ST', ON if str(vacation).upper() in ('ON', '1', 'TRUE') else OFF, uom=UOM_BOOL, force=force)
        freeze = val(FREEZE_ATTR)
        if freeze is not None:
            self.setDriver('GV0', ON if str(freeze).upper() in ('ON', '1', 'TRUE') else OFF, uom=UOM_BOOL, force=force)
        ver = val(VER_ATTR)
        if ver is not None:
            self.setDriver('GV1', safe_int(ver, 0), uom=UOM_RAW, force=force)
        mode = val(MODE_ATTR)
        if mode is not None:
            self.setDriver('GV2', safe_int(mode, 0) if str(mode).isdigit() else 0, uom=UOM_RAW, force=force)

    def set_vacation(self, command=None):
        if command is None:
            command = {}
        try:
            value = int(command.get('value', self.getDriver('ST')))
        except (TypeError, ValueError):
            value = OFF
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_vacation_mode
            self.run_async(set_vacation_mode(self.controller.bridge.controller, bool(value)))
        self.refresh_from_object(force=True)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': OFF, 'uom': UOM_BOOL},
        {'driver': 'GV0', 'value': OFF, 'uom': UOM_BOOL},
        {'driver': 'GV1', 'value': 0, 'uom': UOM_RAW},
        {'driver': 'GV2', 'value': 0, 'uom': UOM_RAW},
    ]
    commands = {
        **ICDeviceNode.commands,
        'SET_VACATION': set_vacation,
    }
