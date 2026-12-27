#!/usr/bin/env python3
"""
Pentair IntelliCenter NodeServer for Polyglot v3.
Local LAN control via pyintellicenter.
"""

import sys

from runtime_check import python_version_ok
from udi_interface import LOGGER


def main():
    try:
        if not python_version_ok():
            from version_gate import run_version_gate

            run_version_gate(_read_version())
            return

        from udi_interface import Interface
        from nodes import (
            VERSION,
            BodyNode,
            ChemNode,
            CircuitNode,
            ClimateNode,
            Controller,
            CoverNode,
            HeaterNode,
            LightNode,
            LightShowNode,
            PumpCircuitNode,
            PumpNode,
            ScheduleNode,
            SensorNode,
            SystemNode,
        )

        polyglot = Interface([
            Controller,
            CircuitNode,
            BodyNode,
            LightNode,
            LightShowNode,
            PumpNode,
            PumpCircuitNode,
            ChemNode,
            HeaterNode,
            ClimateNode,
            SensorNode,
            CoverNode,
            ScheduleNode,
            SystemNode,
        ])
        polyglot.start(VERSION)
        polyglot.updateProfile()
        Controller(polyglot, 'controller', 'controller', 'IntelliCenter Controller')
        polyglot.runForever()
    except (KeyboardInterrupt, SystemExit):
        LOGGER.info('Pentair IntelliCenter NodeServer stopped')
        sys.exit(0)


def _read_version() -> str:
    import re
    from pathlib import Path

    init = Path(__file__).resolve().parent / 'nodes' / '__init__.py'
    text = init.read_text(encoding='utf-8')
    match = re.search(r'^VERSION = "([^"]+)"', text, re.MULTILINE)
    return match.group(1) if match else '0.1.0'


if __name__ == '__main__':
    main()
