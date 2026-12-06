"""Tests d'intégration (I1 à I4).

Méthode ascendante (bottom-up) :
  On intègre d'abord les composants unitaires élémentaires pour construire
  progressivement des fonctionnalités composites (I1 et I2).

Méthode descendante (top-down) :
  On part des flux applicatifs globaux de haut niveau (réception de message
  jusqu'à l'alerte ou la gestion d'erreur) en vérifiant l'enchaînement des couches (I3 et I4).
"""

import pytest
from energy_app.sensors import (
    parse_measurement,
    UnknownSensorError,
)
from energy_app.energy import compute_balance
from energy_app.battery import update_level
from energy_app.alerts import battery_alert, invalid_measurement_alert


def test_i1_bottom_up_sensors_to_energy_balance():
    """I1 (ascendante, obl.) : Messages S1 (1200 W) et S2 (800 W) -> bilan = 400 W.

    Méthode : Ascendante (bottom-up).
    Modules intégrés : sensors.py -> energy.py.
    """
    msg_s1 = {"sensor_id": "S1", "production": 1200, "timestamp": 1718000001}
    msg_s2 = {"sensor_id": "S2", "consumption": 800, "timestamp": 1718000002}

    parsed_s1 = parse_measurement(msg_s1)
    parsed_s2 = parse_measurement(msg_s2)

    balance = compute_balance(parsed_s1["value"], parsed_s2["value"])
    assert balance == 400


def test_i2_bottom_up_energy_balance_to_battery_update():
    """I2 (ascendante, bonus) : Bilan de +500 W avec batterie à 50 % -> niveau = 60.

    Méthode : Ascendante (bottom-up).
    Modules intégrés : energy.py -> battery.py.
    """
    # Calcul du bilan à partir d'une production de 1500 W et d'une consommation de 1000 W
    balance = compute_balance(1500, 1000)
    assert balance == 500

    # Mise à jour du niveau de batterie avec ce bilan
    initial_level = 50
    new_level = update_level(initial_level, balance, duration_h=1.0, capacity_wh=5000)
    assert new_level == 60


def test_i3_top_down_sensor_message_to_battery_alert():
    """I3 (descendante, obl.) : Message S3 (battery = 15) -> parsing -> alerte BATTERIE_FAIBLE.

    Méthode : Descendante (top-down).
    Modules intégrés : sensors.py -> alerts.py.
    """
    raw_message = {"sensor_id": "S3", "battery": 15, "timestamp": 1718000000}

    # Réception et normalisation du message
    measurement = parse_measurement(raw_message)
    assert measurement["metric"] == "battery"

    # Traitement aval de la mesure par le système d'alerte
    alert = battery_alert(measurement["value"])
    assert alert is not None
    assert alert["type"] == "BATTERIE_FAIBLE"
    assert "15 %" in alert["message"]


def test_i4_top_down_sensor_error_to_invalid_measurement_alert():
    """I4 (descendante, bonus) : Message inconnu S99 -> exception interceptée -> alerte MESURE_INVALIDE.

    Méthode : Descendante (top-down).
    Modules intégrés : sensors.py -> alerts.py.
    """
    invalid_message = {"sensor_id": "S99", "production": 500, "timestamp": 1718000000}

    alert = None
    try:
        parse_measurement(invalid_message)
    except UnknownSensorError as exc:
        alert = invalid_measurement_alert(exc)

    assert alert is not None
    assert alert["type"] == "MESURE_INVALIDE"
    assert "Capteur inconnu" in alert["message"]
