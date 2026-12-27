from const import (
    ORPSET_ATTR,
    ORPVAL_ATTR,
    ORPTNK_ATTR,
    PHSET_ATTR,
    PHVAL_ATTR,
    PHTNK_ATTR,
    SALT_ATTR,
    UOM_PERCENT,
    UOM_PH,
    UOM_RAW,
)
from nodes.base import ICDeviceNode


class ChemNode(ICDeviceNode):
    id = 'icchem'

    def update_from_object(self, attrs=None, force=False):
        def val(key):
            if attrs is not None:
                return attrs.get(key)
            return self.get_attr(key)

        mapping = (
            (PHVAL_ATTR, 'GV0', UOM_PH),
            (ORPVAL_ATTR, 'GV1', UOM_RAW),
            (PHTNK_ATTR, 'GV2', UOM_PERCENT),
            (ORPTNK_ATTR, 'GV3', UOM_PERCENT),
            (PHSET_ATTR, 'GV4', UOM_PH),
            (ORPSET_ATTR, 'GV5', UOM_RAW),
            (SALT_ATTR, 'GV6', UOM_RAW),
        )
        for attr, driver, uom in mapping:
            value = val(attr)
            if value is not None:
                self.setDriver(driver, self._temp_driver(value), uom=uom, force=force)

    def set_ph(self, command=None):
        if command is None:
            command = {}
        try:
            ph = float(command.get('value', self.getDriver('GV4')))
        except (TypeError, ValueError):
            return
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_chem_ph_setpoint, set_chem_orp_setpoint
            ic = self.controller.bridge.controller
            self.run_async(set_chem_ph_setpoint(ic, self.objnam, ph))
        self.refresh_from_object(force=True)

    def set_orp(self, command=None):
        if command is None:
            command = {}
        try:
            orp = int(float(command.get('value', self.getDriver('GV5'))))
        except (TypeError, ValueError):
            return
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_chem_orp_setpoint
            self.run_async(set_chem_orp_setpoint(self.controller.bridge.controller, self.objnam, orp))
        self.refresh_from_object(force=True)

    drivers = ICDeviceNode.drivers + [
        {'driver': 'GV0', 'value': 0, 'uom': UOM_PH},
        {'driver': 'GV1', 'value': 0, 'uom': UOM_RAW},
        {'driver': 'GV2', 'value': 0, 'uom': UOM_PERCENT},
        {'driver': 'GV3', 'value': 0, 'uom': UOM_PERCENT},
        {'driver': 'GV4', 'value': 0, 'uom': UOM_PH},
        {'driver': 'GV5', 'value': 0, 'uom': UOM_RAW},
        {'driver': 'GV6', 'value': 0, 'uom': UOM_RAW},
    ]
    commands = {
        **ICDeviceNode.commands,
        'SET_PH': set_ph,
        'SET_ORP': set_orp,
    }
