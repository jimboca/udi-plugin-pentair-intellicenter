"""Map IntelliCenter PoolObject to IoX node classes."""

from const import (
    ALL_LIGHTS_SUBTYPE,
    BODY_SELECTOR_SUBTYPES,
    BODY_TYPE,
    CHEM_TYPE,
    CIRCUIT_TYPE,
    CIRCGRP_TYPE,
    EXTINSTR_TYPE,
    FEATR_TYPE,
    FREEZE_CIRCUIT_SUBTYPE,
    HEATER_TYPE,
    LIGHT_SHOW_SUBTYPES,
    LIGHT_SUBTYPES,
    PMPCIRC_TYPE,
    PUMP_TYPE,
    SCHED_TYPE,
    SENSE_TYPE,
    SYSTEM_TYPE,
)


def pool_subtype(pool_obj):
    return (
        getattr(pool_obj, 'subtype', None)
        or getattr(pool_obj, 'subtyp', None)
        or getattr(pool_obj, 'SUBTYP', '')
        or ''
    ).upper()


def pool_objnam(pool_obj):
    return str(getattr(pool_obj, 'objnam', None) or '')


def is_body_selector_circuit(pool_obj):
    """Pool/Spa body circuits share the body name and are not separate nodes."""
    objtype = getattr(pool_obj, 'objtype', None) or getattr(pool_obj, 'OBJTYP', '')
    return objtype == CIRCUIT_TYPE and pool_subtype(pool_obj) in BODY_SELECTOR_SUBTYPES


def is_internal_x_circuit(pool_obj):
    """Panel-internal X00xx circuits duplicate equipment and All Lights names."""
    objtype = getattr(pool_obj, 'objtype', None) or getattr(pool_obj, 'OBJTYP', '')
    return objtype == CIRCUIT_TYPE and pool_objnam(pool_obj).upper().startswith('X')


def is_freeze_pseudo_circuit(pool_obj):
    """Freeze status belongs on the system node, not a circuit switch."""
    objtype = getattr(pool_obj, 'objtype', None) or getattr(pool_obj, 'OBJTYP', '')
    return objtype == CIRCUIT_TYPE and pool_subtype(pool_obj) == FREEZE_CIRCUIT_SUBTYPE


def is_hidden_feature_object(pool_obj):
    """Skip unnamed panel feature placeholders such as _CFEA."""
    objtype = getattr(pool_obj, 'objtype', None) or getattr(pool_obj, 'OBJTYP', '')
    if objtype != FEATR_TYPE:
        return False
    objnam = pool_objnam(pool_obj)
    sname = str(getattr(pool_obj, 'sname', None) or '')
    return objnam.startswith('_') or sname.startswith('_')


def is_all_lights_circuit(pool_obj):
    objtype = getattr(pool_obj, 'objtype', None) or getattr(pool_obj, 'OBJTYP', '')
    return objtype == CIRCUIT_TYPE and pool_subtype(pool_obj) == ALL_LIGHTS_SUBTYPE


def is_skipped_panel_object(pool_obj):
    return (
        is_body_selector_circuit(pool_obj)
        or is_internal_x_circuit(pool_obj)
        or is_freeze_pseudo_circuit(pool_obj)
        or is_hidden_feature_object(pool_obj)
    )


def circuit_objnam_for_body(model, body):
    """Return the body-selector circuit objnam for a Pool/Spa body, or None."""
    if model is None or body is None:
        return None
    body_name = str(getattr(body, 'sname', None) or '').strip().casefold()
    body_subtype = pool_subtype(body)
    by_name = None
    by_subtype = []
    for obj in model:
        if not is_body_selector_circuit(obj):
            continue
        circuit_name = str(getattr(obj, 'sname', None) or '').strip().casefold()
        if body_name and circuit_name == body_name:
            by_name = obj.objnam
            break
        if body_subtype and pool_subtype(obj) == body_subtype:
            by_subtype.append(obj.objnam)
    if by_name:
        return by_name
    if len(by_subtype) == 1:
        return by_subtype[0]
    return None


def resolve_node_class(pool_obj, enable_schedules=False):
    """Return node class for a PoolObject, or None if skipped."""
    from nodes.BodyNode import BodyNode
    from nodes.ChemNode import ChemNode
    from nodes.CircuitNode import CircuitNode
    from nodes.ClimateNode import ClimateNode
    from nodes.CoverNode import CoverNode
    from nodes.HeaterNode import HeaterNode
    from nodes.LightNode import LightNode
    from nodes.LightShowNode import LightShowNode
    from nodes.PumpCircuitNode import PumpCircuitNode
    from nodes.PumpNode import PumpNode
    from nodes.ScheduleNode import ScheduleNode
    from nodes.SensorNode import SensorNode
    from nodes.SystemNode import SystemNode

    objtype = getattr(pool_obj, 'objtype', None) or getattr(pool_obj, 'OBJTYP', '')
    subtyp = pool_subtype(pool_obj)

    if objtype == SYSTEM_TYPE:
        return SystemNode
    if objtype == BODY_TYPE:
        return BodyNode
    if objtype == SENSE_TYPE:
        return SensorNode
    if objtype == PUMP_TYPE:
        return PumpNode
    if objtype == PMPCIRC_TYPE:
        return PumpCircuitNode
    if objtype == CHEM_TYPE:
        return ChemNode
    if objtype == HEATER_TYPE:
        if subtyp in ('ULTRA', 'ULTRATEMP'):
            return ClimateNode
        return HeaterNode
    if objtype == EXTINSTR_TYPE:
        if subtyp and subtyp != 'COVER':
            return None
        return CoverNode
    if objtype == SCHED_TYPE:
        if not enable_schedules:
            return None
        return ScheduleNode
    if objtype in (CIRCUIT_TYPE, CIRCGRP_TYPE, FEATR_TYPE):
        if is_skipped_panel_object(pool_obj):
            return None
        if subtyp in LIGHT_SHOW_SUBTYPES:
            return LightShowNode
        if subtyp in LIGHT_SUBTYPES:
            return LightNode
        return CircuitNode
    return None
