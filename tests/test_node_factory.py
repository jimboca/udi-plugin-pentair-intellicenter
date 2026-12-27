from const import CIRCUIT_TYPE, BODY_TYPE, LIGHT_SUBTYPES, PUMP_TYPE, SENSE_TYPE
from nodes.factory import resolve_node_class


class FakePoolObject:
    def __init__(self, objnam, objtype, subtype='', sname=None):
        self.objnam = objnam
        self.objtype = objtype
        self.subtype = subtype
        self.sname = sname or objnam
        self._data = {}

    def __getitem__(self, key):
        return self._data.get(key)


def test_resolve_circuit():
    cls = resolve_node_class(FakePoolObject('C0001', CIRCUIT_TYPE, 'GENERIC'))
    assert cls.id == 'iccirc'


def test_skip_body_selector_circuits():
    assert resolve_node_class(FakePoolObject('C0001', CIRCUIT_TYPE, 'SPA', 'Spa')) is None
    assert resolve_node_class(FakePoolObject('C0006', CIRCUIT_TYPE, 'POOL', 'Pool')) is None


def test_skip_internal_and_placeholder_objects():
    from const import FEATR_TYPE

    assert resolve_node_class(FakePoolObject('X0053', CIRCUIT_TYPE, 'Generic', 'All Lights Off')) is None
    assert resolve_node_class(FakePoolObject('X0054', CIRCUIT_TYPE, 'Generic', 'All Lights On')) is None
    assert resolve_node_class(FakePoolObject('_FEA2', CIRCUIT_TYPE, 'FRZ', 'Freeze')) is None
    assert resolve_node_class(FakePoolObject('_CFEA', FEATR_TYPE, '', '_CFEA')) is None
    assert resolve_node_class(FakePoolObject('_A111', CIRCUIT_TYPE, 'ALL', 'All Lights On')).id == 'iccirc'
    assert resolve_node_class(FakePoolObject('FTR01', CIRCUIT_TYPE, 'GENERIC', 'Jets')).id == 'iccirc'


def test_circuit_objnam_for_body_matches_name():
    from nodes.factory import circuit_objnam_for_body

    body = FakePoolObject('B1202', BODY_TYPE, 'SPA', 'Spa')
    circuit = FakePoolObject('C0001', CIRCUIT_TYPE, 'SPA', 'Spa')
    other = FakePoolObject('C0003', CIRCUIT_TYPE, 'GENERIC', 'Air Blower')
    assert circuit_objnam_for_body([body, circuit, other], body) == 'C0001'


def test_resolve_body():
    cls = resolve_node_class(FakePoolObject('B0001', BODY_TYPE, 'POOL'))
    assert cls.id == 'icbody'


def test_resolve_light():
    cls = resolve_node_class(FakePoolObject('C0003', CIRCUIT_TYPE, 'INTELLI'))
    assert cls.id == 'iclight'


def test_resolve_light_subtype_attr():
    obj = FakePoolObject('C0002', CIRCUIT_TYPE, 'INTELLI')
    assert 'INTELLI' in LIGHT_SUBTYPES
    assert resolve_node_class(obj).id == 'iclight'


def test_resolve_pump():
    cls = resolve_node_class(FakePoolObject('P0001', PUMP_TYPE, 'VSF'))
    assert cls.id == 'icpump'


def test_resolve_sensor():
    cls = resolve_node_class(FakePoolObject('S0001', SENSE_TYPE, 'POOL'))
    assert cls.id == 'icsense'


def test_skip_schedule_when_disabled():
    from const import SCHED_TYPE
    cls = resolve_node_class(FakePoolObject('SCH1', SCHED_TYPE), enable_schedules=False)
    assert cls is None


def test_include_schedule_when_enabled():
    from const import SCHED_TYPE
    cls = resolve_node_class(FakePoolObject('SCH1', SCHED_TYPE), enable_schedules=True)
    assert cls.id == 'icsched'
