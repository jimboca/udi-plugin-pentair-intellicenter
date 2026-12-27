"""Minimal controller shown when PG3 Python is below 3.12."""

import sys

from udi_interface import LOGGER, Node

from const import CONN_FAILED, ERR_FAILED, UOM_INDEX
from runtime_check import python_version_notice


class VersionGateController(Node):
    """Registers a PG3 Notice and exits — avoids importing pyintellicenter."""

    id = 'controller'
    drivers = [
        {'driver': 'ST', 'value': CONN_FAILED, 'uom': UOM_INDEX},
        {'driver': 'ERR', 'value': ERR_FAILED, 'uom': UOM_INDEX},
    ]
    commands = {}

    def __init__(self, poly, primary, address, name):
        super().__init__(poly, primary, address, name)
        self.Notices = poly.Notices
        self._notice_msg = python_version_notice()
        poly.subscribe(poly.START, self.handler_start, address)
        poly.subscribe(poly.ADDNODEDONE, self.handler_add_node_done, address)
        self.Notices.clear()
        self.Notices['python'] = self._notice_msg
        LOGGER.error(self._notice_msg)
        poly.ready()
        poly.addNode(self, conn_status='ST')

    def handler_start(self):
        LOGGER.error('Pentair IntelliCenter NodeServer exiting: %s', self._notice_msg)
        self.setDriver('ST', CONN_FAILED, uom=UOM_INDEX, force=True)
        self.setDriver('ERR', ERR_FAILED, uom=UOM_INDEX, force=True)
        sys.exit(1)

    def handler_add_node_done(self, data):
        if isinstance(data, dict) and data.get('address') == self.address:
            self.handler_start()


def run_version_gate(version: str) -> None:
    from udi_interface import Interface

    polyglot = Interface([VersionGateController])
    polyglot.start(version)
    try:
        polyglot.updateProfile()
    except Exception:
        LOGGER.exception('Profile update skipped during Python version gate')
    VersionGateController(polyglot, 'controller', 'controller', 'IntelliCenter Controller')
    polyglot.runForever()
