import sys
import types
from unittest.mock import MagicMock


class _FakeHeaterType:
    OFF = 'OFF'
    HEATER = 'HEATER'
    ULTRA_TEMP = 'ULTRA_TEMP'


def _install_pyintellicenter_stub():
    if 'pyintellicenter' in sys.modules:
        return
    pkg = types.ModuleType('pyintellicenter')
    pkg.HeaterType = _FakeHeaterType
    pkg.ICConnectionHandler = MagicMock
    pkg.ICModelController = MagicMock
    pkg.PoolModel = MagicMock
    pkg.discover_intellicenter_units = MagicMock
    exc = types.ModuleType('pyintellicenter.exceptions')
    exc.ICError = Exception
    exc.ICConnectionError = ConnectionError
    exc.ICTimeoutError = TimeoutError
    exc.ICCommandError = RuntimeError
    exc.ICResponseError = RuntimeError
    pkg.ICConnectionError = exc.ICConnectionError
    pkg.ICTimeoutError = exc.ICTimeoutError
    pkg.ICError = exc.ICError
    sys.modules['pyintellicenter'] = pkg
    sys.modules['pyintellicenter.exceptions'] = exc


_install_pyintellicenter_stub()
