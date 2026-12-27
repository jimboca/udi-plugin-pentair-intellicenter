from const import (
    COVER_CLOSED,
    COVER_MOVING,
    COVER_OPEN,
    NORMAL_ATTR,
    POSIT_ATTR,
    STATUS_ATTR,
    UOM_INDEX,
)
from nodes.base import ICDeviceNode


class CoverNode(ICDeviceNode):
    id = 'iccover'

    def _cover_index(self, posit, status, normal):
        for value in (posit, normal, status):
            text = str(value or '').upper()
            if text in ('OPEN', 'OPENING', 'ON', '1'):
                return COVER_OPEN
            if text in ('CLOSE', 'CLOSING', 'CLOSED', 'OFF', '0'):
                return COVER_CLOSED
            if text in ('MOVING', 'ACTIVE'):
                return COVER_MOVING
        return COVER_CLOSED

    def update_from_object(self, attrs=None, force=False):
        def val(key):
            if attrs is not None and key in attrs:
                return attrs.get(key)
            return self.get_attr(key)

        posit = val(POSIT_ATTR)
        status = val(STATUS_ATTR)
        normal = val(NORMAL_ATTR)
        if posit is not None or status is not None or normal is not None:
            self.setDriver(
                'ST',
                self._cover_index(posit, status, normal),
                uom=UOM_INDEX,
                force=force,
            )

    def _cover_cmd(self, action):
        if self.controller.bridge and self.controller.bridge.controller:
            from intellicenter_client.commands import set_cover_state
            self.run_async(
                set_cover_state(self.controller.bridge.controller, self.objnam, action)
            )
        self.refresh_from_object(force=True)

    def cmd_open(self, command=None):
        self._cover_cmd('open')

    def cmd_close(self, command=None):
        self._cover_cmd('close')

    def cmd_stop(self, command=None):
        self._cover_cmd('stop')

    drivers = ICDeviceNode.drivers + [
        {'driver': 'ST', 'value': COVER_CLOSED, 'uom': UOM_INDEX},
    ]
    commands = {
        **ICDeviceNode.commands,
        'OPEN': cmd_open,
        'CLOSE': cmd_close,
        'STOP': cmd_stop,
    }
