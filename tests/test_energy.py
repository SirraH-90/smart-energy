"""Tests unitaires pour le module energy (E1 à E4)."""

import pytest
from energy_app.energy import compute_balance, has_surplus, validate_power


def test_e1_balance_positive_with_surplus():
    """E1 (obl.) : Production 1200 W, consommation 800 W -> bilan = 400, surplus vrai."""
    balance = compute_balance(1200, 800)
    assert balance == 400
    assert has_surplus(1200, 800) is True


def test_e2_balance_negative_without_surplus():
    """E2 (bonus) : Production 300 W, consommation 900 W -> bilan = -600, surplus faux."""
    balance = compute_balance(300, 900)
    assert balance == -600
    assert has_surplus(300, 900) is False


def test_e3_negative_production():
    """E3 (obl.) : Production négative (-100) doit lever ValueError."""
    with pytest.raises(ValueError):
        compute_balance(-100, 800)


def test_e4_negative_consumption():
    """E4 (bonus) : Consommation négative (-1) doit lever ValueError."""
    with pytest.raises(ValueError):
        compute_balance(1200, -1)
