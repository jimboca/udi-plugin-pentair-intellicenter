import re


def get_valid_node_name(name):
    if name is None:
        return 'IntelliCenter Device'
    name = bytes(str(name), 'utf-8').decode('utf-8', 'ignore')
    cleaned = re.sub(r"[<>`~!@#$%^&*(){}[\]?/\\;:\"']+", '', name).strip()
    return cleaned or 'IntelliCenter Device'


def get_valid_node_address(objnam):
    """Stable IoX address from IntelliCenter object name."""
    if not objnam:
        return 'icunknown'
    return re.sub(r'[^A-Za-z0-9]', '', str(objnam))[:14].lower()


def safe_float(value, default=0.0, prec=2):
    if value is None or value == '':
        return default
    try:
        return round(float(value), prec)
    except (TypeError, ValueError):
        return default


def safe_int(value, default=0):
    if value is None or value == '':
        return default
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def as_bool(val, default=False):
    if val is None:
        return default
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in ('1', 'true', 'yes', 'on')


def status_is_on(status):
    if status is None:
        return False
    text = str(status).strip().upper()
    return text in ('ON', '1', 'TRUE', 'YES', 'ACTIVE', 'RUNNING', '10')


def heater_mode_key(mode):
    from const import HEATER_MODE_FROM_PANEL

    if mode is None:
        return 'off'
    text = str(mode).strip().lower().replace(' ', '_')
    return HEATER_MODE_FROM_PANEL.get(text, 'off')
