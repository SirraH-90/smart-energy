"""Tests unitaires pour le module alerts (A1 à A4)."""

import pytest
from energy_app.alerts import battery_alert, invalid_measurement_alert
from energy_app.sensors import UnknownSensorError


def test_a1_battery_alert_when_low():
    """A1 (obl.) : Niveau 15 % -> alerte de type BATTERIE_FAIBLE."""
    alert = battery_alert(15)
    assert alert == {"type": "BATTERIE_FAIBLE", "message": "Batterie faible : 15 %"}


def test_a2_no_battery_alert_when_normal():
    """A2 (bonus) : Niveau 80 % -> aucune alerte (None)."""
    assert battery_alert(80) is None


def test_a3_battery_alert_invalid_level():
    """A3 (obl.) : Niveau 120 % -> ValueError."""
    with pytest.raises(ValueError):
        battery_alert(120)


def test_a4_invalid_measurement_alert():
    """A4 (bonus) : Erreur 'capteur inconnu' -> alerte de type MESURE_INVALIDE."""
    error = UnknownSensorError("Capteur inconnu : S99")
    alert = invalid_measurement_alert(error)
    assert alert["type"] == "MESURE_INVALIDE"
    assert "Capteur inconnu : S99" in alert["message"]
