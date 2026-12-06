"""Tests unitaires pour le module battery (B1 à B6)."""

import pytest
from energy_app.battery import validate_level, is_low, update_level


def test_b1_level_low():
    """B1 (obl.) : Niveau 15 % -> is_low vrai."""
    assert is_low(15) is True


def test_b2_level_not_low_at_threshold():
    """B2 (bonus) : Niveau 50 % puis 20 % (limite) -> is_low faux dans les deux cas."""
    assert is_low(50) is False
    assert is_low(20) is False


def test_b3_invalid_levels_out_of_bounds():
    """B3 (obl.) : Niveau 120 % puis -5 -> ValueError."""
    with pytest.raises(ValueError):
        validate_level(120)
    with pytest.raises(ValueError):
        validate_level(-5)


def test_b4_update_level_normal():
    """B4 (bonus) : Niveau 50 %, bilan +500 W pendant 1 h (capacité 5000 Wh) -> niveau = 60."""
    new_level = update_level(50, 500, duration_h=1.0, capacity_wh=5000)
    assert new_level == 60


def test_b5_update_level_capped_at_100():
    """B5 (bonus) : Niveau 99 %, bilan +5000 W pendant 1 h -> niveau plafonné à 100."""
    new_level = update_level(99, 5000, duration_h=1.0, capacity_wh=5000)
    assert new_level == 100


def test_b6_update_level_floored_at_0():
    """B6 (bonus) : Niveau 5 %, bilan -2000 W pendant 1 h -> niveau plancher à 0."""
    new_level = update_level(5, -2000, duration_h=1.0, capacity_wh=5000)
    assert new_level == 0
