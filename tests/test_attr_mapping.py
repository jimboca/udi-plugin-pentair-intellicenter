from const import HEATER_MODE_INDEX, LIGHT_EFFECT_INDEX, ON, OFF, STATUS_ATTR
from node_funcs import (
    as_bool,
    get_valid_node_address,
    get_valid_node_name,
    heater_mode_key,
    status_is_on,
)


def test_node_address_sanitized():
    assert get_valid_node_address('C0003') == 'c0003'


def test_node_name_strips_bad_chars():
    assert get_valid_node_name('Pool <Light>') == 'Pool Light'


def test_status_is_on():
    assert status_is_on('ON') is True
    assert status_is_on('off') is False
    assert status_is_on('10') is True
    assert status_is_on('4') is False


def test_as_bool_strings():
    assert as_bool('true') is True
    assert as_bool('false') is False
    assert as_bool(True) is True


def test_heater_mode_from_panel_numbers():
    assert heater_mode_key('1') == 'off'
    assert heater_mode_key('2') == 'heater'
    assert HEATER_MODE_INDEX[heater_mode_key('2')] == 1


def test_light_effect_indices():
    assert LIGHT_EFFECT_INDEX['PARTY'] == 0
    assert LIGHT_EFFECT_INDEX['MAGNTAR'] == 10
