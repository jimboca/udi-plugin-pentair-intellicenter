from const import LIGHT_EFFECTS, LIGHT_EFFECT_BY_INDEX, LIGHT_EFFECT_INDEX


def test_light_effects_roundtrip():
    for idx, name in enumerate(LIGHT_EFFECTS):
        assert LIGHT_EFFECT_INDEX[name] == idx
        assert LIGHT_EFFECT_BY_INDEX[idx] == name


def test_party_effect_index():
    assert LIGHT_EFFECT_INDEX['PARTY'] == 0
