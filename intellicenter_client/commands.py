"""Command helpers mapping IoX actions to pyintellicenter ICModelController methods."""

from __future__ import annotations

from const import GPM_ATTR, PHSET_ATTR, ORPSET_ATTR, POSIT_ATTR, SPEED_ATTR


async def set_property(controller, objnam: str, attrs: dict):
    return await controller._queue_property_change(objnam, attrs)


_HEAT_MODE_TO_HEATERTYPE = {
    'off': 'OFF',
    'heater': 'HEATER',
    'solar_pref': 'SOLAR_PREFERRED',
    'solar_only': 'SOLAR_ONLY',
    'ultra_temp': 'ULTRA_TEMP',
    'ultra_temp_pref': 'ULTRA_TEMP_PREFERRED',
    'hybrid': 'HYBRID_HYBRID',
    'dual': 'HYBRID_DUAL',
}


async def set_body_heat_mode(controller, objnam: str, mode: str):
    if hasattr(controller, 'set_heat_mode'):
        from pyintellicenter import HeaterType
        attr = _HEAT_MODE_TO_HEATERTYPE.get(str(mode).lower(), 'OFF')
        enum_val = getattr(HeaterType, attr, HeaterType.OFF)
        return await controller.set_heat_mode(objnam, enum_val)
    return await set_property(controller, objnam, {'MODE': mode})


async def set_body_heating_setpoint(controller, objnam: str, temperature: float):
    temp = int(round(float(temperature)))
    if hasattr(controller, 'set_heating_setpoint'):
        return await controller.set_heating_setpoint(objnam, temp)
    if hasattr(controller, 'set_setpoint'):
        return await controller.set_setpoint(objnam, temp)
    return await set_property(controller, objnam, {'LOTMP': str(temp)})


async def set_climate_temperature(controller, objnam: str, temperature: float):
    return await set_body_heating_setpoint(controller, objnam, temperature)


async def set_climate_preset(controller, objnam: str, preset_idx: int):
    from const import CLIMATE_PRESET_BY_INDEX
    preset = CLIMATE_PRESET_BY_INDEX.get(preset_idx, 'heat')
    if preset == 'off':
        return await set_body_heat_mode(controller, objnam, 'off')
    if preset == 'cool':
        if hasattr(controller, 'set_heat_mode'):
            from pyintellicenter import HeaterType
            return await controller.set_heat_mode(objnam, HeaterType.ULTRA_TEMP)
        return await set_property(controller, objnam, {'MODE': 'COOL'})
    return await set_body_heat_mode(controller, objnam, 'heater')


async def set_heater_mode(controller, objnam: str, mode: str):
    return await set_body_heat_mode(controller, objnam, mode)


async def set_chem_ph_setpoint(controller, objnam: str, value: float):
    if hasattr(controller, 'set_ph_setpoint'):
        return await controller.set_ph_setpoint(objnam, value)
    return await set_property(controller, objnam, {PHSET_ATTR: str(value)})


async def set_chem_orp_setpoint(controller, objnam: str, value: int):
    if hasattr(controller, 'set_orp_setpoint'):
        return await controller.set_orp_setpoint(objnam, value)
    return await set_property(controller, objnam, {ORPSET_ATTR: str(value)})


async def set_pump_circuit_speed(controller, objnam: str, speed: int):
    if hasattr(controller, 'set_pump_circuit_speed'):
        return await controller.set_pump_circuit_speed(objnam, speed)
    return await set_property(controller, objnam, {SPEED_ATTR: str(speed)})


async def set_pump_circuit_flow(controller, objnam: str, gpm: float):
    if hasattr(controller, 'set_pump_circuit_flow'):
        return await controller.set_pump_circuit_flow(objnam, gpm)
    return await set_property(controller, objnam, {GPM_ATTR: str(gpm)})


async def set_cover_state(controller, objnam: str, action: str):
    action = action.lower()
    if hasattr(controller, 'set_cover_state') and action in ('open', 'close'):
        return await controller.set_cover_state(objnam, action == 'open')
    if action == 'open':
        state = 'ON'
    elif action == 'close':
        state = 'OFF'
    else:
        state = 'OFF'
    return await set_property(controller, objnam, {POSIT_ATTR: state})


async def set_vacation_mode(controller, enabled: bool):
    if hasattr(controller, 'set_vacation_mode'):
        return await controller.set_vacation_mode(enabled)
    return await set_property(controller, 'SYSTEM', {'VACFLO': 'ON' if enabled else 'OFF'})
