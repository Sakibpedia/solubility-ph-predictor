from solubilityph.core import analyze, profile, solubility


def test_base_is_more_soluble_at_low_ph():
    assert solubility(2, 7, 0.1, "base") > solubility(8, 7, 0.1, "base")


def test_acid_is_more_soluble_at_high_ph():
    assert solubility(8, 5, 0.1, "acid") > solubility(2, 5, 0.1, "acid")


def test_profile_length():
    assert len(profile([1, 4, 7], 5, 1)) == 3
