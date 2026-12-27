"""Shared constants for Pentair IntelliCenter NodeServer."""

UOM_INDEX = 25
UOM_BOOL = 2
UOM_ONOFF = 78
UOM_TEMP_F = 17
UOM_TEMP_C = 4
UOM_WATTS = 82
UOM_RPM = 120
UOM_GPM = 143
UOM_RAW = 56
UOM_PERCENT = 51
UOM_PH = 98

CONN_DISCONNECTED = 0
CONN_CONNECTED = 1
CONN_CONNECTING = 2
CONN_FAILED = 3

ERR_OK = 0
ERR_FAILED = 1
ERR_OFFLINE = 2
ERR_TIMEOUT = 3

ON = 1
OFF = 0

COVER_CLOSED = 0
COVER_OPEN = 1
COVER_STOPPED = 2
COVER_MOVING = 3

PUMP_SELECT_RPM = 0
PUMP_SELECT_GPM = 1

# pyintellicenter object type strings
BODY_TYPE = 'BODY'
CHEM_TYPE = 'CHEM'
CIRCUIT_TYPE = 'CIRCUIT'
CIRCGRP_TYPE = 'CIRCGRP'
EXTINSTR_TYPE = 'EXTINSTR'
FEATR_TYPE = 'FEATR'
HEATER_TYPE = 'HEATER'
PMPCIRC_TYPE = 'PMPCIRC'
PUMP_TYPE = 'PUMP'
SCHED_TYPE = 'SCHED'
SENSE_TYPE = 'SENSE'
SYSTEM_TYPE = 'SYSTEM'

# Attribute name constants (match pyintellicenter.attributes)
ACT_ATTR = 'ACT'
ALK_ATTR = 'ALK'
BODY_ATTR = 'BODY'
CALC_ATTR = 'CALC'
CIRCUIT_ATTR = 'CIRC'
COOL_ATTR = 'COOL'
CYACID_ATTR = 'CYACID'
FEATR_ATTR = 'FEATR'
FREEZE_ATTR = 'FREEZE'
GPM_ATTR = 'GPM'
GROUP_ATTR = 'GROUP'
HEATER_ATTR = 'HEATER'
HITMP_ATTR = 'HITMP'
HTMODE_ATTR = 'HTMODE'
LISTORD_ATTR = 'LISTORD'
LOTMP_ATTR = 'LOTMP'
LSTTMP_ATTR = 'LSTTMP'
MAX_ATTR = 'MAX'
MAXF_ATTR = 'MAXF'
MIN_ATTR = 'MIN'
MINF_ATTR = 'MINF'
MODE_ATTR = 'MODE'
NORMAL_ATTR = 'NORMAL'
POSIT_ATTR = 'POSIT'
PROPNAME_ATTR = 'PROPNAME'
ORPHI_ATTR = 'ORPHI'
ORPLO_ATTR = 'ORPLO'
ORPSET_ATTR = 'ORPSET'
ORPTNK_ATTR = 'ORPTNK'
ORPVAL_ATTR = 'ORPVAL'
ORPVOL_ATTR = 'ORPVOL'
PARENT_ATTR = 'PARENT'
PHHI_ATTR = 'PHHI'
PHLO_ATTR = 'PHLO'
PHSET_ATTR = 'PHSET'
PHTNK_ATTR = 'PHTNK'
PHVAL_ATTR = 'PHVAL'
PHVOL_ATTR = 'PHVOL'
PRIM_ATTR = 'PRIM'
PWR_ATTR = 'PWR'
QUALTY_ATTR = 'QUALTY'
RPM_ATTR = 'RPM'
SALT_ATTR = 'SALT'
SEC_ATTR = 'SEC'
SELECT_ATTR = 'SELECT'
SERVICE_ATTR = 'SERVICE'
SNAME_ATTR = 'SNAME'
SOURCE_ATTR = 'SOURCE'
SPEED_ATTR = 'SPEED'
STATUS_ATTR = 'STATUS'
SUBTYP_ATTR = 'SUBTYP'
SUPER_ATTR = 'SUPER'
TIME_ATTR = 'TIME'
USE_ATTR = 'USE'
VACFLO_ATTR = 'VACFLO'
VER_ATTR = 'VER'
VOL_ATTR = 'VOL'

BODY_SELECTOR_SUBTYPES = frozenset({'POOL', 'SPA'})
ALL_LIGHTS_SUBTYPE = 'ALL'
FREEZE_CIRCUIT_SUBTYPE = 'FRZ'
LIGHT_SUBTYPES = frozenset({'LIGHT', 'INTELLI', 'GLOW', 'GLOWT', 'MAGIC2', 'DIMMER'})
LIGHT_SHOW_SUBTYPES = frozenset({'LITSHO', 'SHOW'})
COLOR_EFFECT_SUBTYPES = frozenset({'INTELLI', 'GLOW', 'MAGIC2', 'DIMMER'})
PUMP_STATUS_ON = '10'
PUMP_STATUS_OFF = '4'

LIGHT_EFFECTS = (
    'PARTY',
    'ROMAN',
    'CARIB',
    'AMERCA',
    'SSET',
    'ROYAL',
    'BLUER',
    'GREENR',
    'REDR',
    'WHITER',
    'MAGNTAR',
)

PARAM_DEFAULTS = {
    'host': '192.168.1.100',
    'transport': 'tcp',
    'auto_discover': True,
    'keepalive_interval': 90,
    'reconnect_delay': 30,
    'enable_schedules': False,
    'change_node_names': True,
}

PLACEHOLDER_HOST = '192.168.1.100'

DEFAULT_ATTRIBUTES_MAP = {
    BODY_TYPE: {
        SNAME_ATTR,
        HEATER_ATTR,
        HITMP_ATTR,
        HTMODE_ATTR,
        LOTMP_ATTR,
        LSTTMP_ATTR,
        MODE_ATTR,
        STATUS_ATTR,
        VOL_ATTR,
    },
    CIRCUIT_TYPE: {
        SNAME_ATTR,
        STATUS_ATTR,
        USE_ATTR,
        SUBTYP_ATTR,
        FEATR_ATTR,
        GROUP_ATTR,
        TIME_ATTR,
    },
    CIRCGRP_TYPE: {SNAME_ATTR, STATUS_ATTR, USE_ATTR, CIRCUIT_ATTR},
    FEATR_TYPE: {SNAME_ATTR, STATUS_ATTR, SUBTYP_ATTR},
    CHEM_TYPE: {
        SNAME_ATTR,
        BODY_ATTR,
        PRIM_ATTR,
        SEC_ATTR,
        SUPER_ATTR,
        SUBTYP_ATTR,
        PHVAL_ATTR,
        ORPVAL_ATTR,
        PHTNK_ATTR,
        ORPTNK_ATTR,
        QUALTY_ATTR,
        PHVOL_ATTR,
        ORPVOL_ATTR,
        PHSET_ATTR,
        ORPSET_ATTR,
        ALK_ATTR,
        CALC_ATTR,
        CYACID_ATTR,
        PHHI_ATTR,
        PHLO_ATTR,
        ORPHI_ATTR,
        ORPLO_ATTR,
        SALT_ATTR,
    },
    EXTINSTR_TYPE: {SNAME_ATTR, STATUS_ATTR, NORMAL_ATTR, POSIT_ATTR, SUBTYP_ATTR},
    HEATER_TYPE: {SNAME_ATTR, BODY_ATTR, COOL_ATTR, LISTORD_ATTR, SUBTYP_ATTR},
    PUMP_TYPE: {
        SNAME_ATTR,
        STATUS_ATTR,
        PWR_ATTR,
        RPM_ATTR,
        GPM_ATTR,
        MAX_ATTR,
        MIN_ATTR,
        MAXF_ATTR,
        MINF_ATTR,
        SUBTYP_ATTR,
    },
    PMPCIRC_TYPE: {
        SNAME_ATTR,
        PARENT_ATTR,
        CIRCUIT_ATTR,
        SELECT_ATTR,
        SPEED_ATTR,
        GPM_ATTR,
    },
    SENSE_TYPE: {SNAME_ATTR, SOURCE_ATTR},
    SCHED_TYPE: {SNAME_ATTR, ACT_ATTR, VACFLO_ATTR},
    SYSTEM_TYPE: {MODE_ATTR, SERVICE_ATTR, VACFLO_ATTR, VER_ATTR, PROPNAME_ATTR},
}

LIGHT_EFFECT_INDEX = {name: idx for idx, name in enumerate(LIGHT_EFFECTS)}
LIGHT_EFFECT_BY_INDEX = {idx: name for idx, name in enumerate(LIGHT_EFFECTS)}

HEATER_MODE_INDEX = {
    'off': 0,
    'heater': 1,
    'solar_pref': 2,
    'solar_only': 3,
    'ultra_temp': 4,
    'ultra_temp_pref': 5,
    'hybrid': 6,
    'dual': 7,
}
HEATER_MODE_BY_INDEX = {v: k for k, v in HEATER_MODE_INDEX.items()}
# Panel MODE values from pyintellicenter.HeaterType (OFF=1, HEATER=2, ...).
HEATER_MODE_FROM_PANEL = {
    '0': 'off',
    '1': 'off',
    '2': 'heater',
    '3': 'solar_only',
    '4': 'solar_pref',
    '5': 'ultra_temp',
    '6': 'ultra_temp_pref',
    '7': 'hybrid',
    '8': 'ultra_temp',
    '9': 'hybrid',
    '10': 'dual',
    'off': 'off',
    'heater': 'heater',
    'solar_only': 'solar_only',
    'solar_preferred': 'solar_pref',
    'solar_pref': 'solar_pref',
    'ultra_temp': 'ultra_temp',
    'ultra_temp_preferred': 'ultra_temp_pref',
    'ultra_temp_pref': 'ultra_temp_pref',
    'hybrid': 'hybrid',
    'hybrid_gas': 'hybrid',
    'hybrid_ultra_temp': 'ultra_temp',
    'hybrid_hybrid': 'hybrid',
    'hybrid_dual': 'dual',
    'dual': 'dual',
}

CLIMATE_PRESET_INDEX = {
    'off': 0,
    'heat': 1,
    'cool': 2,
    'auto': 3,
}
CLIMATE_PRESET_BY_INDEX = {v: k for k, v in CLIMATE_PRESET_INDEX.items()}

MIN_TEMP_F = 40
MAX_TEMP_F = 104
MIN_TEMP_C = 5
MAX_TEMP_C = 40

NODE_ADD_GAP_SEC = 0.25
