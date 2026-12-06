"""Tests de sécurité (X1 à X6).

Chaque test documente :
1. La situation malveillante.
2. Le comportement attendu.
3. Le résultat qui valide le test.
"""

import pytest
from energy_app.sensors import (
    parse_measurement,
    hash_sensor_id,
    load_registry,
    REGISTRY_PATH,
    UnknownSensorError,
    SensorMismatchError,
    ReplayError,
    ReplayGuard,
)
from energy_app.battery import validate_level


def test_x1_falsified_sensor_id():
    """X1 (obl.) : Identifiant falsifié (capteur inconnu S99).

    1. Situation malveillante : Un attaquant injecte un message avec un identifiant
       contrefait ou non homologué (ex. 'S99') pour perturber le système.
    2. Comportement attendu : Le système recherche l'empreinte dans le registre,
       ne la trouve pas et rejette immédiatement le message avec UnknownSensorError.
    3. Résultat validant le test : parse_measurement lève UnknownSensorError.
    """
    message = {"sensor_id": "S99", "production": 500, "timestamp": 1718000000}
    with pytest.raises(UnknownSensorError):
        parse_measurement(message)


def test_x2_sensor_role_spoofing():
    """X2 (obl.) : Usurpation de rôle / type de mesure (S1 envoie battery).

    1. Situation malveillante : Un capteur compromis (S1, panneau solaire) tente
       d'envoyer une métrique pour laquelle il n'est pas habilité ('battery' au lieu de 'production').
    2. Comportement attendu : Le système vérifie les permissions associées à l'empreinte
       du capteur et détecte la non-concordance de la mesure avec SensorMismatchError.
    3. Résultat validant le test : parse_measurement lève SensorMismatchError.
    """
    message = {"sensor_id": "S1", "battery": 50, "timestamp": 1718000000}
    with pytest.raises(SensorMismatchError):
        parse_measurement(message)


def test_x3_manipulated_measurement_values():
    """X3 (obl.) : Mesure manipulée hors limites (batterie à 120 % puis -5 %).

    1. Situation malveillante : Un attaquant modifie la valeur physique transmise
       avec des grandeurs aberrantes (120 % ou -5 %) pour fausser les calculs d'énergie.
    2. Comportement attendu : Les fonctions de validation vérifient les bornes
       physiques admissibles [0, 100] et rejettent les valeurs hors limites.
    3. Résultat validant le test : validate_level lève ValueError pour 120 et -5.
    """
    with pytest.raises(ValueError):
        validate_level(120)

    with pytest.raises(ValueError):
        validate_level(-5)


def test_x4_replay_attack():
    """X4 (bonus) : Attaque par rejeu (message renvoyé avec timestamp identique ou plus ancien).

    1. Situation malveillante : Un attaquant intercepte un message valide et le réémet
       ultérieurement sur le bus pour tromper le récepteur (rejeu de données).
    2. Comportement attendu : Le ReplayGuard vérifie que l'horodatage est strictement
       croissant pour un capteur donné et refuse tout message identique ou antérieur.
    3. Résultat validant le test : Le premier appel passe, mais les appels avec un horodatage
       égal ou inférieur lèvent ReplayError sans mettre à jour l'horodatage valide.
    """
    guard = ReplayGuard()
    initial_timestamp = 1718000010

    # Premier message légitime accepté
    guard.check("S1", initial_timestamp)

    # Rejeu avec le même horodatage -> ReplayError
    with pytest.raises(ReplayError):
        guard.check("S1", initial_timestamp)

    # Rejeu avec un horodatage plus ancien -> ReplayError
    with pytest.raises(ReplayError):
        guard.check("S1", initial_timestamp - 5)


def test_x5_hash_used_as_sensor_id():
    """X5 (bonus) : Utilisation du hash SHA-256 à la place de l'identifiant.

    1. Situation malveillante : Un attaquant ayant extrait l'empreinte SHA-256
       de S3 tente de s'en servir directement comme identifiant dans le payload IoT.
    2. Comportement attendu : Le système applique la fonction de hachage sur la valeur reçue ;
       le hash d'un hash ne correspond à aucune empreinte enregistrée dans le registre.
    3. Résultat validant le test : parse_measurement lève UnknownSensorError.
    """
    registry = load_registry()
    salt = registry["salt"]
    s3_digest = hash_sensor_id("S3", salt)

    message = {"sensor_id": s3_digest, "battery": 15, "timestamp": 1718000000}
    with pytest.raises(UnknownSensorError):
        parse_measurement(message)


def test_x6_no_cleartext_sensor_ids_in_registry():
    """X6 (bonus) : Confidentialité du registre (aucun identifiant en clair dans sensors.json).

    1. Situation malveillante : Fuite ou divulgation du fichier sensors.json stocké
       sur le serveur ou sur le dépôt Git.
    2. Comportement attendu : Le fichier ne doit contenir que des empreintes SHA-256 salées,
       sans faire apparaître les identifiants originaux S1, S2 et S3 en clair.
    3. Résultat validant le test : La chaîne textuelle du fichier ne contient aucun des identifiants S1, S2, S3.
    """
    registry_content = REGISTRY_PATH.read_text(encoding="utf-8")
    assert "S1" not in registry_content
    assert "S2" not in registry_content
    assert "S3" not in registry_content
