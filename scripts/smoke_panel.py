#!/usr/bin/env python3
"""Read-only smoke: connect, classify equipment, print IoX node mapping."""

import asyncio
import sys
from collections import Counter

from pyintellicenter import ICConnectionHandler, ICModelController, PoolModel

from const import DEFAULT_ATTRIBUTES_MAP
from nodes.factory import resolve_node_class

# udi_interface redirects stdout into logs/debug.log on import.
sys.stdout = sys.__stdout__
sys.stderr = sys.__stderr__

HOST = sys.argv[1] if len(sys.argv) > 1 else '192.168.1.189'


async def main():
    model = PoolModel(DEFAULT_ATTRIBUTES_MAP)
    controller = ICModelController(HOST, model, transport='tcp')
    handler = ICConnectionHandler(controller)
    await handler.start()
    try:
        info = controller.system_info
        print('SYSTEM', getattr(info, 'prop_name', None), getattr(info, 'sw_version', None))
        counts = Counter()
        skipped = 0
        for obj in model:
            cls = resolve_node_class(obj, enable_schedules=False)
            if cls is None:
                skipped += 1
                continue
            counts[cls.id] += 1
            subtype = obj.subtype or ''
            label = ''
            if obj.objtype == 'SYSTEM':
                try:
                    label = obj['PROPNAME'] or 'IntelliCenter System'
                except Exception:
                    label = 'IntelliCenter System'
            else:
                label = obj.sname or ''
            print(f'{cls.id}\t{obj.objnam}\t{obj.objtype}\t{subtype}\t{label}')
        print('NODES', dict(counts))
        print('SKIPPED', skipped)
    finally:
        await handler.astop()


if __name__ == '__main__':
    asyncio.run(main())
