"""Tests unitaires pour le module sensors (S1 à S7)."""

import pytest
from energy_app.sensors import (
    parse_measurement,
    hash_sensor_id,
    load_registry,
    UnknownSensorError,
    InvalidMeasurement,
)


def test_s1_valid_battery_measurement():
    """S1 (obl.) : Capteur connu S3 envoie battery = 15."""
    message = {"sensor_id": "S3", "battery": 15, "timestamp": 1718000000}
    result = parse_measurement(message)
    assert result["sensor_id"] == "S3"
    assert result["metric"] == "battery"
    assert result["value"] == 15
    assert result["timestamp"] == 1718000000


def test_s2_valid_production_measurement():
    """S2 (bonus) : Capteur connu S1 envoie production = 1200."""
    message = {"sensor_id": "S1", "production": 1200, "timestamp": 1718000000}
    result = parse_measurement(message)
    assert result["sensor_id"] == "S1"
    assert result["metric"] == "production"
    assert result["value"] == 1200
    assert result["timestamp"] == 1718000000


def test_s3_unknown_sensor_id():
    """S3 (obl.) : Identifiant inconnu S99 doit lever UnknownSensorError."""
    message = {"sensor_id": "S99", "production": 500, "timestamp": 1718000000}
    with pytest.raises(UnknownSensorError):
        parse_measurement(message)


def test_s4_missing_timestamp():
    """S4 (bonus) : Message sans timestamp doit lever InvalidMeasurement."""
    message = {"sensor_id": "S1", "production": 1200}
    with pytest.raises(InvalidMeasurement):
        parse_measurement(message)


def test_s5_non_numeric_value():
    """S5 (bonus) : Valeur non numérique ('abc') doit lever InvalidMeasurement."""
    message = {"sensor_id": "S1", "production": "abc", "timestamp": 1718000000}
    with pytest.raises(InvalidMeasurement):
        parse_measurement(message)


def test_s6_multiple_metrics_in_message():
    """S6 (bonus) : Deux mesures dans le même message doit lever InvalidMeasurement."""
    message = {
        "sensor_id": "S1",
        "production": 1200,
        "consumption": 800,
        "timestamp": 1718000000,
    }
    with pytest.raises(InvalidMeasurement):
        parse_measurement(message)


def test_s7_hash_sensor_id():
    """S7 (bonus) : Propriétés du hachage de l'identifiant (64 car., déterministe, distinct)."""
    registry = load_registry()
    salt = registry["salt"]
    h1_first = hash_sensor_id("S1", salt)
    h1_second = hash_sensor_id("S1", salt)
    h2 = hash_sensor_id("S2", salt)

    # Empreinte SHA-256 hexadécimale de 64 caractères
    assert len(h1_first) == 64
    # Empreinte différente du texte en clair
    assert h1_first != "S1"
    # Propriété déterministe
    assert h1_first == h1_second
    # Deux identifiants distincts ont des empreintes distinctes
    assert h1_first != h2
