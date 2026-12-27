from const import PLACEHOLDER_HOST, PARAM_DEFAULTS
from intellicenter_client.mdns import (
    host_from_bonjour_payload,
    is_intellicenter_service,
    units_from_bonjour_payload,
    unwrap_services,
)


# Live PG3 `_http._tcp` browse on 2026-12-26.
PANEL = {
    'name': 'Pentair -i194050 -nBersaglio',
    'fqdn': 'Pentair -i194050 -nBersaglio._http._tcp.local',
    'host': 'pentair.local',
    'port': 6680,
    'addresses': ['192.168.1.189'],
}


def test_param_defaults():
    assert PARAM_DEFAULTS['transport'] == 'tcp'
    assert PARAM_DEFAULTS['keepalive_interval'] == 90


def test_placeholder_host():
    assert PLACEHOLDER_HOST == '192.168.1.100'


def test_circuit_type_matches_panel():
    from const import CIRCUIT_TYPE
    assert CIRCUIT_TYPE == 'CIRCUIT'


def test_validate_requires_host_without_discover():
    from nodes.Controller import Controller

    ctrl = object.__new__(Controller)
    ctrl.Params = type('P', (), {'get': lambda self, k: {'host': PLACEHOLDER_HOST, 'auto_discover': False}.get(k), 'load': lambda *a: None})()
    ctrl.Notices = type('N', (), {'__setitem__': lambda *a: None, 'delete': lambda *a: None})()
    assert ctrl._validate_params() is False


class _MemParams(dict):
    def get(self, key, default=None):
        return super().get(key, default)


def test_eisyui_seeds_all_missing_params_without_waiting_for_echo():
    from nodes.Controller import Controller

    ctrl = object.__new__(Controller)
    stored = {'host': PLACEHOLDER_HOST, 'transport': 'tcp', 'auto_discover': True}
    ctrl.Params = _MemParams(stored)
    ctrl.poly = type('P', (), {'pg3init': {'isEisyui': True}})()
    assert ctrl._seed_missing_params(stored) is False
    for key, default in PARAM_DEFAULTS.items():
        assert ctrl.Params[key] == stored.get(key, default)


def test_pg3_seeds_one_missing_param_and_waits_for_echo():
    from nodes.Controller import Controller

    ctrl = object.__new__(Controller)
    stored = {'host': PLACEHOLDER_HOST, 'transport': 'tcp', 'auto_discover': True}
    ctrl.Params = _MemParams(stored)
    ctrl.poly = type('P', (), {'pg3init': {'isEisyui': False}})()
    assert ctrl._seed_missing_params(stored) is True
    assert 'keepalive_interval' in ctrl.Params
    assert 'change_node_names' not in ctrl.Params


def test_unwrap_pg3_mdns_payload():
    payload = {'command': 'bonjour', 'success': True, 'mdns': [PANEL]}
    assert unwrap_services(payload) == [PANEL]


def test_match_intellicenter_http_name():
    assert is_intellicenter_service(PANEL) is True
    assert is_intellicenter_service({
        'name': 'IntelliCenter Pentair -i194050 -nBersaglio',
        'port': 6680,
    }) is True
    assert is_intellicenter_service({'name': 'Office Printer', 'port': 80}) is False
    assert is_intellicenter_service({'name': 'eisy http', 'host': 'eisy.local'}) is False


def test_host_from_bonjour_uses_ipv4_not_local_name():
    payload = {
        'command': 'bonjour',
        'mdns': [
            {'name': 'eisy http', 'addresses': ['192.168.1.89'], 'port': 80},
            PANEL,
        ],
    }
    assert host_from_bonjour_payload(payload) == '192.168.1.189'
    units = units_from_bonjour_payload(payload)
    assert units[0]['name'].startswith('Pentair')
    assert units[0]['port'] == 6680


def test_bonjour_ignores_local_host_without_ipv4():
    payload = {
        'mdns': [{
            'name': 'Pentair -i194050 -nBersaglio',
            'host': 'pentair.local',
            'port': 6680,
        }],
    }
    assert host_from_bonjour_payload(payload) is None
