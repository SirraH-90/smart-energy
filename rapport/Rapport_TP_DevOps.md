# Rapport de travaux pratiques

## 1. Page de garde

**Université Ibn Khaldoun de Tiaret**  
Département de Mathématiques et d'Informatique  
Master Sécurité informatique  
Module : DevOps

<br>

# Les tests continus dans DevOps

### Application simplifiée de gestion intelligente de l'énergie solaire

| Information | Valeur |
|---|---|
| Étudiant(e) | À compléter |
| Enseignant | Abdelkader Ouared |
| Environnement de travail | Visual Studio Code avec Antigravity |
| Dépôt du projet | [SirraH-90/smart-energy](https://github.com/SirraH-90/smart-energy) |
| Date de remise | À compléter |
| Année universitaire | À compléter |

<br><br>

**Travail pratique — Rapport académique**

---

## 2. Introduction

L'intégration continue consiste à vérifier automatiquement un projet logiciel à chaque changement important, notamment lorsqu'un développeur envoie du code ou propose une modification. Elle vise à repérer tôt les régressions et à rendre le résultat des vérifications reproductible. Les tests automatisés constituent un élément central de cette démarche : ils vérifient que les fonctions respectent les comportements attendus, tandis qu'un service d'intégration continue exécute ces vérifications dans un environnement distinct de celui du poste de développement.

Ce travail pratique étudie cette démarche sur une application Python simplifiée de gestion de l'énergie solaire. Des messages simulés représentent les mesures de trois capteurs : production photovoltaïque, consommation électrique et niveau de batterie. Le projet valide ces messages, calcule le bilan énergétique, met à jour le niveau de batterie et prépare des alertes.

Le rapport décrit le code et les tests présents, puis rend compte de deux exécutions distinctes : une exécution locale avec Pytest et une exécution réelle sur GitHub Actions. Ces résultats ne sont pas confondus : les versions de Python et de Pytest diffèrent entre les deux environnements. Le rapport distingue également la réussite d'un test de la portée réelle de la règle de sécurité qu'il vérifie.

## 3. Objectifs du TP

Les objectifs pédagogiques et techniques sont les suivants :

1. décomposer un petit système en modules ayant chacun une responsabilité identifiable ;
2. vérifier les règles fonctionnelles à l'aide de tests unitaires ;
3. vérifier les échanges entre modules par des tests d'intégration ;
4. examiner des scénarios de sécurité portant sur l'identité des capteurs, leurs mesures, le rejeu de messages et le registre ;
5. utiliser Pytest pour découvrir, exécuter et rapporter les tests ;
6. versionner le projet avec Git et le publier sur GitHub ;
7. automatiser l'installation et les tests sur GitHub Actions à la suite d'un `push` ou d'un `pull_request` vers `main`.

Le projet permet aussi de discuter des limites : un test positif ne prouve que le comportement testé, dans les conditions testées. Il ne démontre pas à lui seul la sécurité complète de l'application.

## 4. Présentation du système intelligent de gestion de l'énergie

Le scénario décrit une maison équipée de panneaux solaires, d'une batterie et de trois capteurs IoT simulés. Le projet associe chaque identifiant de capteur à une seule mesure autorisée :

| Capteur | Mesure autorisée | Unité |
|---|---|---|
| S1 | `production` | W |
| S2 | `consumption` | W |
| S3 | `battery` | % |

Un message est représenté par un dictionnaire Python qui comprend un identifiant, un horodatage et exactement une des trois mesures. Exemple de forme valide :

```python
{"sensor_id": "S3", "battery": 15, "timestamp": 1718000000}
```

Le traitement fonctionnel attendu suit ces étapes :

1. recevoir et analyser un message ;
2. vérifier que le capteur est enregistré et que la mesure correspond à son rôle ;
3. transmettre les valeurs de production et de consommation au calcul du bilan ;
4. utiliser, dans les scénarios concernés, le bilan pour mettre à jour le niveau de batterie ;
5. créer une alerte si la batterie est sous le seuil de 20 %, ou transformer une erreur de mesure en alerte.

Il s'agit d'une simulation en mémoire : le projet ne met pas en œuvre de communication réseau, de matériel solaire réel, de stockage de données ni de service de déploiement. Les tests d'intégration assemblent directement les fonctions Python.

> **Emplacement réservé — Figure 1 : Architecture générale du système**
>
> Description : représentation des capteurs S1, S2 et S3, de leurs messages, des modules applicatifs et du chemin allant de la mesure à un bilan ou à une alerte.  
> Fichier image à insérer : `figure_01_architecture.png`  
> Capture à réaliser : dans VS Code, ouvrir l'image de contexte fournie `docs/contexte_energie_intelligente_v2.png` et capturer le diagramme entier, ou capturer votre schéma final s'il a été préparé séparément. Ne pas substituer une capture fictive.

## 5. Architecture et organisation du projet

Le dépôt est organisé autour de trois groupes : le paquet applicatif, les tests et la configuration de l'intégration continue. Les fichiers de documentation et le script de génération du registre complètent ces groupes.

```text
smart-energy/
├── .github/workflows/tests.yml
├── docs/
│   ├── contexte_energie_intelligente_v2.png
│   └── tp_tests_continus_energie.tex
├── energy_app/
│   ├── alerts.py
│   ├── battery.py
│   ├── energy.py
│   ├── sensors.py
│   └── data/sensors.json
├── scripts/generate_registry.py
├── tests/
│   ├── test_alerts.py
│   ├── test_battery.py
│   ├── test_energy.py
│   ├── test_integration.py
│   ├── test_security.py
│   └── test_sensors.py
├── README.md
├── TESTS_A_ECRIRE.md
├── pytest.ini
└── requirements.txt
```

Les rôles principaux sont :

| Élément | Responsabilité |
|---|---|
| `energy_app/sensors.py` | Charger le registre, vérifier l'identifiant et normaliser les mesures. |
| `energy_app/energy.py` | Valider les puissances et calculer le bilan production moins consommation. |
| `energy_app/battery.py` | Valider un niveau, détecter un niveau bas et calculer un nouveau niveau. |
| `energy_app/alerts.py` | Produire des dictionnaires d'alerte. |
| `energy_app/data/sensors.json` | Associer les empreintes des identifiants aux mesures permises. |
| `tests/` | Regrouper tests unitaires, d'intégration et de sécurité. |
| `.github/workflows/tests.yml` | Décrire l'exécution automatique des tests sur GitHub Actions. |
| `scripts/generate_registry.py` | Régénérer le registre à partir de la liste des capteurs incluse dans le script. |

La séparation rend les fonctions de calcul et de validation testables sans lancer un serveur ni connecter un matériel. Elle implique aussi que la coordination entre fonctions doit être vérifiée par des tests d'intégration.

> **Emplacement réservé — Figure 2 : Structure du projet dans VS Code**
>
> Description : vue de l'explorateur de fichiers montrant les dossiers applicatifs, tests, documentation et workflow.  
> Fichier image à insérer : `figure_02_structure_projet.png`  
> Capture à réaliser : dans l'explorateur VS Code, déplier `energy_app/`, `tests/`, `docs/` et `.github/workflows/` afin que la structure soit lisible.

## 6. Environnement de travail et outils utilisés

L'environnement observé pendant la vérification locale est le suivant :

| Outil ou paramètre | Valeur observée |
|---|---|
| Éditeur demandé | Visual Studio Code avec Antigravity |
| Système d'exploitation local | Linux |
| Interpréteur local | Python 3.14.10 |
| Version locale de Pytest | 9.1.1 |
| Environnement virtuel actif lors de la vérification | Non |
| Dépendance déclarée | `pytest>=8.0`, dans `requirements.txt` |
| Configuration Pytest | `pytest.ini` : `pythonpath = .`, `testpaths = tests` |
| Environnement du workflow | `ubuntu-latest`, Python 3.12 |

La commande `pytest -v` exécute la suite avec le détail des noms de tests et de leur état. Le paramètre `-v` facilite l'identification d'un test en échec. La commande `pytest -v tests/test_security.py` cible séparément le fichier de sécurité.

La reproductibilité est améliorée lorsque les dépendances sont installées selon `requirements.txt` dans un environnement isolé. Lors du relevé local décrit dans ce rapport, aucun environnement virtuel n'était actif ; Pytest était disponible dans l'interpréteur système. Le workflow crée, pour sa part, un environnement GitHub propre et installe les dépendances qui y sont déclarées.

## 7. Explication détaillée des modules

### 7.1 `sensors.py` — réception et validation des messages

Le module [sensors.py](../energy_app/sensors.py) prend en charge les messages IoT simulés et les informations du registre. `load_registry()` lit le JSON ; `hash_sensor_id()` calcule une empreinte SHA-256 hexadécimale à partir du sel concaténé avec l'identifiant. `expected_metric()` cherche cette empreinte dans le registre et renvoie la mesure associée. Un identifiant non reconnu déclenche `UnknownSensorError`.

`parse_measurement()` vérifie que le message est un dictionnaire, que le capteur est connu, que le champ `timestamp` est présent, qu'une seule métrique autorisée apparaît et que sa valeur est numérique. Il vérifie aussi que la métrique correspond au rôle enregistré du capteur. En cas de succès, la fonction renvoie les champs normalisés `sensor_id`, `metric`, `value` et `timestamp`. Les erreurs dédiées `UnknownSensorError`, `SensorMismatchError` et `ReplayError` héritent de `InvalidMeasurement`, elle-même dérivée de `ValueError`.

`ReplayGuard.check()` conserve en mémoire le dernier horodatage par capteur. Un horodatage égal ou plus ancien que le précédent entraîne `ReplayError`. Ce garde est une classe utilisable séparément ; le code de `parse_measurement()` ne l'appelle pas automatiquement.

Le registre [sensors.json](../energy_app/data/sensors.json) contient les empreintes, les mesures autorisées, l'algorithme et un sel. Le fait de ne pas y écrire les identifiants en clair évite leur exposition directe dans ce fichier, mais ne constitue pas une authentification cryptographique du capteur.

> **Emplacement réservé — Figure 3 : Module `sensors.py`**
>
> Description : extrait lisible montrant l'analyse du message, la recherche dans le registre et les erreurs métier.  
> Fichier image à insérer : `figure_03_module_sensors.png`  
> Capture à réaliser : dans l'éditeur VS Code, ouvrir `energy_app/sensors.py` et cadrer les fonctions de validation et les exceptions, sans masquer le nom du fichier.

### 7.2 `energy.py` — bilan énergétique

Le module [energy.py](../energy_app/energy.py) valide les puissances puis calcule le bilan en watts :

```text
bilan = production - consommation
```

`validate_power()` rejette les booléens, les valeurs qui ne sont pas des nombres et les puissances négatives. `compute_balance()` valide les deux entrées avant la soustraction. `has_surplus()` renvoie vrai uniquement lorsque le bilan est strictement positif.

Exemple : une production de 1 200 W et une consommation de 800 W donnent `1 200 - 800 = 400 W`, donc un surplus. À l'inverse, 300 W de production et 900 W de consommation donnent `-600 W`, sans surplus.

> **Emplacement réservé — Figure 4 : Module `energy.py`**
>
> Description : fonctions de validation et de calcul du bilan de puissance.  
> Fichier image à insérer : `figure_04_module_energy.png`  
> Capture à réaliser : dans VS Code, ouvrir `energy_app/energy.py` et cadrer `validate_power`, `compute_balance` et `has_surplus`.

### 7.3 `battery.py` — validation et évolution du niveau

Le module [battery.py](../energy_app/battery.py) définit un seuil bas de 20 % et une capacité par défaut de 5 000 Wh. `validate_level()` accepte uniquement un nombre non booléen dans l'intervalle de 0 à 100. `is_low()` renvoie vrai pour un niveau strictement inférieur à 20 % ; exactement 20 % n'est donc pas considéré comme faible.

`update_level()` convertit le bilan sur une durée en variation d'énergie, puis en variation de pourcentage :

```text
variation_Wh = bilan_W × durée_h
variation_% = variation_Wh ÷ capacité_Wh × 100
nouveau_niveau = niveau_initial + variation_%
```

Par exemple, 500 W pendant une heure représentent 500 Wh. Pour une capacité de 5 000 Wh, cela correspond à 10 points de pourcentage ; une batterie à 50 % passe ainsi à 60 %. Le résultat est plafonné à 100 % et planché à 0 %.

> **Emplacement réservé — Figure 5 : Module `battery.py`**
>
> Description : seuils, validation du niveau et calcul de mise à jour de la batterie.  
> Fichier image à insérer : `figure_05_module_battery.png`  
> Capture à réaliser : dans VS Code, ouvrir `energy_app/battery.py` et cadrer `validate_level`, `is_low` et `update_level`.

### 7.4 `alerts.py` — production des alertes

Le module [alerts.py](../energy_app/alerts.py) expose deux fonctions. `battery_alert()` valide le niveau puis renvoie `None` lorsque le niveau est normal ou un dictionnaire de type `BATTERIE_FAIBLE` lorsque le niveau est sous 20 %. Le message inclut la valeur du niveau. `invalid_measurement_alert()` transforme une erreur reçue en dictionnaire de type `MESURE_INVALIDE`, avec son texte comme message.

Cette interface permet au test d'intégration de vérifier un résultat exploitable par un éventuel appelant, sans introduire dans ce TP un système réel de notification.

> **Emplacement réservé — Figure 6 : Module `alerts.py`**
>
> Description : fonctions générant une alerte de batterie faible ou une alerte de mesure invalide.  
> Fichier image à insérer : `figure_06_module_alerts.png`  
> Capture à réaliser : dans VS Code, ouvrir `energy_app/alerts.py` et cadrer les deux fonctions et leurs formats de retour.

## 8. Tests unitaires avec Pytest

Un test unitaire vérifie une fonction ou un comportement circonscrit, avec des entrées contrôlées. Pytest découvre les fonctions dont le nom commence par `test_`, exécute les assertions et signale les exceptions attendues avec `pytest.raises`. Les tests du dépôt sont répartis par module.

| Fichier | Tests | Scénarios et résultats attendus |
|---|---:|---|
| `tests/test_sensors.py` | 7 | S1 : S3 fournit une batterie à 15 % et la mesure normalisée est renvoyée ; S2 : S1 fournit 1 200 W ; S3 : S99 déclenche `UnknownSensorError` ; S4 : horodatage absent rejeté ; S5 : valeur textuelle rejetée ; S6 : plusieurs mesures rejetées ; S7 : empreinte de 64 caractères, déterministe et distincte pour S1/S2. |
| `tests/test_energy.py` | 4 | E1 : 1 200 − 800 = 400 W et surplus vrai ; E2 : 300 − 900 = −600 W et surplus faux ; E3/E4 : production ou consommation négative déclenche `ValueError`. |
| `tests/test_battery.py` | 6 | B1 : 15 % est faible ; B2 : 50 % et la limite de 20 % ne le sont pas ; B3 : 120 % et −5 % sont rejetés ; B4 : 50 % + 500 W pendant 1 h devient 60 % ; B5 : dépassement plafonné à 100 % ; B6 : baisse planchée à 0 %. |
| `tests/test_alerts.py` | 4 | A1 : 15 % produit `BATTERIE_FAIBLE` ; A2 : 80 % renvoie `None` ; A3 : 120 % déclenche `ValueError` ; A4 : une erreur de capteur devient `MESURE_INVALIDE`. |

Les tests positifs vérifient les résultats utiles du domaine ; les tests négatifs s'assurent que des entrées invalides ne produisent pas silencieusement des résultats normaux. Les cas limites vérifient notamment le seuil strict de 20 % et le bornage du niveau de batterie.

> **Emplacement réservé — Figure 7 : Tests unitaires des capteurs**
>
> Description : code des scénarios S1 à S7.  
> Fichier image à insérer : `figure_07_tests_sensors.png`  
> Capture à réaliser : dans VS Code, ouvrir `tests/test_sensors.py` et montrer les tests nommés S1 à S7.

> **Emplacement réservé — Figure 8 : Tests unitaires de l'énergie**
>
> Description : cas de bilan positif, bilan négatif et puissances négatives.  
> Fichier image à insérer : `figure_08_tests_energy.png`  
> Capture à réaliser : dans VS Code, ouvrir `tests/test_energy.py` et cadrer les quatre scénarios E1 à E4.

> **Emplacement réservé — Figure 9 : Tests unitaires de la batterie**
>
> Description : vérifications de seuil, de bornes et de variation du niveau.  
> Fichier image à insérer : `figure_09_tests_battery.png`  
> Capture à réaliser : dans VS Code, ouvrir `tests/test_battery.py` et cadrer les scénarios B1 à B6.

> **Emplacement réservé — Figure 10 : Tests unitaires des alertes**
>
> Description : alerte basse, absence d'alerte, rejet d'un niveau invalide et conversion d'erreur.  
> Fichier image à insérer : `figure_10_tests_alerts.png`  
> Capture à réaliser : dans VS Code, ouvrir `tests/test_alerts.py` et cadrer les scénarios A1 à A4.

## 9. Tests d'intégration : Bottom-up et Top-down

Les tests d'intégration vérifient des échanges entre plusieurs modules. Le projet en comprend quatre. Leurs docstrings les qualifient de tests ascendants ou descendants, conformément aux méthodes annoncées dans la fiche du TP.

### Approche ascendante (Bottom-up)

L'approche ascendante assemble les fonctions depuis des composants de niveau inférieur :

- **I1 — capteurs vers bilan (obligatoire)** : les messages valides de S1 (1 200 W) et de S2 (800 W) sont analysés par `parse_measurement`; les valeurs normalisées sont données à `compute_balance`. Résultat attendu et observé : 400 W.
- **I2 — bilan vers batterie (bonus)** : `compute_balance(1500, 1000)` produit 500 W, puis `update_level(50, 500, 1 h, 5 000 Wh)` renvoie 60 %. Ce test relie énergie et batterie.

### Approche descendante (Top-down)

L'approche descendante part d'un scénario métier plus complet :

- **I3 — message de batterie vers alerte (obligatoire)** : le message de S3 avec `battery = 15` est analysé, puis transmis à `battery_alert`. Le résultat attendu est une alerte `BATTERIE_FAIBLE`.
- **I4 — erreur de capteur vers alerte (bonus)** : un message de S99 provoque `UnknownSensorError`, que le test intercepte puis transforme en alerte `MESURE_INVALIDE`.

Ces tests vérifient des chemins entre fonctions réelles du projet. Les tests I3 et I4 sont décrits comme descendants dans les fichiers, mais n'utilisent pas de doublures ou de mocks ; ils enchaînent directement les composants disponibles. Ils ne constituent pas une validation d'un service IoT ou d'une interface utilisateur absente du dépôt.

> **Emplacement réservé — Figure 11 : Tests d'intégration**
>
> Description : scénarios I1 à I4 et indications Bottom-up/Top-down.  
> Fichier image à insérer : `figure_11_tests_integration.png`  
> Capture à réaliser : dans VS Code, ouvrir `tests/test_integration.py` et cadrer les noms des quatre tests avec leurs assertions principales.

## 10. Tests de sécurité X1 à X6

Les tests de sécurité examinent des entrées ou comportements malveillants. X1 à X3 sont obligatoires dans le sujet ; X4 à X6 sont des compléments. Les six sont présents et passent dans l'exécution locale relevée. La colonne « portée réelle » précise ce que le test démontre, sans généraliser au-delà de son assertion.

| ID | Menace et scénario réellement testé | Résultat attendu et assertion | Portée et limite |
|---|---|---|---|
| X1 — obligatoire | L'identifiant `S99` apparaît dans un message de production. | `parse_measurement()` lève `UnknownSensorError`. | Vérifie le rejet d'un identifiant absent du registre ; ne teste pas l'authenticité cryptographique de l'émetteur. |
| X2 — obligatoire | Le capteur S1 envoie `battery` au lieu de sa métrique autorisée `production`. | `parse_measurement()` lève `SensorMismatchError`. | Vérifie l'association capteur/métrique enregistrée ; cette association n'est pas une signature de message. |
| X3 — obligatoire | Les niveaux 120 % puis −5 % sont fournis directement à `validate_level()`. | Chaque appel lève `ValueError`. | Vérifie la fonction de validation des niveaux. **Le test ne transmet pas ces valeurs à `parse_measurement()`** ; il ne démontre donc pas à lui seul le rejet, au point d'entrée, d'un message IoT dont la valeur de batterie est hors limites. |
| X4 — bonus | `ReplayGuard.check()` reçoit deux fois le même horodatage pour S1, puis un horodatage plus ancien. | Le premier appel est accepté ; les suivants lèvent `ReplayError`. | Vérifie l'objet `ReplayGuard` isolément. **Le garde n'est pas invoqué par `parse_measurement()`** et son état est conservé dans l'instance en mémoire ; l'intégration au flux complet n'est pas testée. |
| X5 — bonus | L'empreinte calculée pour S3 est réutilisée comme `sensor_id`. | `parse_measurement()` lève `UnknownSensorError`. | Vérifie qu'une empreinte envoyée comme identifiant ne correspond pas à une entrée enregistrée après nouveau hachage. |
| X6 — bonus | Le contenu texte de `sensors.json` est inspecté. | Les sous-chaînes `S1`, `S2` et `S3` sont absentes du texte. | Vérifie l'absence de ces identifiants littéraux dans ce fichier ; ne protège ni le reste du dépôt ni un secret ailleurs. |

### Discussion sur le registre et le hachage

SHA-256 est une fonction de hachage, pas un mécanisme d'authentification complet. Le registre ne conserve pas les identifiants en clair, mais le sel est également présent dans le JSON du dépôt. Comme `S1`, `S2` et `S3` sont courts et prévisibles, une personne qui obtient le registre et le sel peut tester hors ligne ces quelques possibilités et comparer les empreintes. Le hachage ne prouve pas qu'un message provient effectivement du capteur légitime : un dispositif d'authentification doit également protéger l'échange et gérer des secrets ou clés de façon appropriée.

Parmi les pistes d'amélioration figurent l'emploi d'identifiants aléatoires de grande entropie et d'un protocole d'authentification par clé secrète ou signature, avec stockage et renouvellement maîtrisés des clés. Il faudrait aussi intégrer explicitement une vérification d'horodatage au flux de réception et tester les limites physiques de la mesure dès le traitement du message.

> **Emplacement réservé — Figure 12 : Tests de sécurité**
>
> Description : code et assertions des scénarios X1 à X6, sans afficher de secret réel.  
> Fichier image à insérer : `figure_12_tests_securite.png`  
> Capture à réaliser : dans VS Code, ouvrir `tests/test_security.py` et cadrer les six tests ainsi que leurs exceptions attendues.

## 11. Configuration de l'intégration continue avec GitHub Actions

Le workflow [tests.yml](../.github/workflows/tests.yml) s'exécute lors d'un `push` ou d'un `pull_request` ciblant la branche `main`. Il comporte un job nommé `test`, exécuté sur `ubuntu-latest`, dont les étapes sont :

1. récupérer le dépôt avec `actions/checkout@v4` ;
2. installer Python 3.12 avec `actions/setup-python@v5` ;
3. mettre à niveau `pip` et installer `requirements.txt` ;
4. lancer `pytest -v`.

Cette automatisation apporte un contrôle reproductible sur un runner distant. Une réussite locale ne préjuge pas de la réussite distante ; inversement, le résultat de GitHub Actions correspond au commit effectivement testé par le workflow.

> **Emplacement réservé — Figure 13 : Configuration `tests.yml`**
>
> Description : déclencheurs, version Python et étapes du job de test.  
> Fichier image à insérer : `figure_13_configuration_tests_yml.png`  
> Capture à réaliser : dans VS Code, ouvrir `.github/workflows/tests.yml` et cadrer l'ensemble du workflow ou deux captures lisibles qui couvrent tout le fichier.

## 12. Gestion des versions avec Git et publication sur GitHub

Git enregistre l'évolution du projet sous forme de commits. La branche `main` est reliée au dépôt distant `origin`, dont l'URL est `https://github.com/SirraH-90/smart-energy.git`. Lors de la vérification du 11 décembre 2026, `HEAD` et `origin/main` pointaient tous deux vers le commit `0d50aaf03b05682a37ed0b62f8eb12b17f3334cb` et `git status --short --branch` indiquait une branche synchronisée sans modification préalable.

Le premier commit distant observé porte le message `Add smart-energy project and CI tests`. Il est le commit déclencheur de l'exécution GitHub Actions décrite dans la section suivante. Le rapport et sa checklist sont créés localement après cette vérification ; ils ne sont pas inclus dans le commit distant examiné et aucun `push` n'a été exécuté dans le cadre de la préparation de ce rapport.

Pour consulter l'historique et l'état du projet, les commandes usuelles sont :

```bash
git status --short --branch
git log --oneline --decorate -5
git remote -v
```

Avant de publier une modification, il convient de vérifier les fichiers ajoutés, le diff préparé et les secrets, puis de créer un commit explicite et de pousser uniquement la branche attendue. Le fichier `.gitignore` observé exclut notamment `.venv/`, `__pycache__/`, `.pytest_cache/`, `.env` et plusieurs extensions courantes de clés privées. Cette exclusion réduit les risques d'ajout accidentel, mais ne remplace pas une vérification du contenu.

> **Emplacement réservé — Figure 14 : Dépôt GitHub**
>
> Description : page du dépôt montrant son nom, sa branche principale et les fichiers du projet.  
> Fichier image à insérer : `figure_14_depot_github.png`  
> Capture à réaliser : dans un navigateur ouvert sur [github.com/SirraH-90/smart-energy](https://github.com/SirraH-90/smart-energy), capturer la page d'accueil du dépôt avec `main` et la liste des fichiers visibles.

## 13. Résultats des tests et tableaux récapitulatifs

### 13.1 Exécution locale

La commande `pytest -v` a été exécutée localement le 11 décembre 2026 avec Python 3.14.10 et Pytest 9.1.1. La sortie indique 31 tests collectés, 31 réussis, aucun échec et aucune erreur :

| Indicateur local | Résultat |
|---|---:|
| Tests collectés | 31 |
| PASSED | 31 |
| FAILED | 0 |
| ERROR | 0 |
| Résumé Pytest affiché | `31 passed in 0.15s` |

L'exécution séparée de `pytest -v tests/test_security.py` a collecté six tests : **6 passed in 0.05s**, aucun échec ni erreur. Ces résultats décrivent les tests présents ; les limites de portée de X3 et X4 sont détaillées à la section 10.

### 13.2 Résumé des scénarios par famille

| Famille | Identifiants | Nombre | Statut observé localement |
|---|---|---:|---|
| Capteurs | S1–S7 | 7 | 7 réussis |
| Énergie | E1–E4 | 4 | 4 réussis |
| Batterie | B1–B6 | 6 | 6 réussis |
| Alertes | A1–A4 | 4 | 4 réussis |
| Intégration | I1–I4 | 4 | 4 réussis |
| Sécurité | X1–X6 | 6 | 6 réussis |
| **Total** |  | **31** | **31 réussis** |

Selon la fiche du TP, 13 scénarios sont obligatoires et 18 sont proposés en bonus. Les 31 cas sont présents dans le projet et réussissent dans le relevé local.

### 13.3 Exécution réelle sur GitHub Actions

L'API GitHub et les journaux du workflow ont été vérifiés. L'exécution **Tests #1**, déclenchée par un `push` sur `main` le 6 décembre 2026, concerne le commit `0d50aaf03b05682a37ed0b62f8eb12b17f3334cb`. Son job `test` est terminé avec la conclusion `success`. Les journaux indiquent Python 3.12.16, Pytest 9.2.0 et `31 passed in 0.05s`.

| Environnement | Python | Pytest | Résultat | Source |
|---|---|---|---|---|
| Poste local, 11 décembre 2026 | 3.14.10 | 9.1.1 | 31/31 passés ; sécurité 6/6 | Exécutions locales `pytest -v` et `pytest -v tests/test_security.py`. |
| GitHub Actions, 6 décembre 2026 | 3.12.16 | 9.2.0 | 31/31 passés ; job `success` | [Exécution Tests #1](https://github.com/SirraH-90/smart-energy/actions/runs/47707859428), commit `0d50aaf`. |

Il s'agit de deux observations distinctes à des dates et sur des versions différentes. Les journaux distants contiennent également des avertissements de dépréciation liés à Node.js pour les actions utilisées par le runner ; ils n'ont pas fait échouer cette exécution.

> **Emplacement réservé — Figure 15 : Résultat GitHub Actions**
>
> Description : exécution distante terminée avec l'état `success` et son commit associé.  
> Fichier image à insérer : `figure_15_resultat_github_actions.png`  
> Capture à réaliser : sur GitHub, ouvrir Actions → workflow « Tests » → exécution #1, et montrer le statut final ainsi que le commit.

> **Emplacement réservé — Figure 16 : Résultat complet Pytest (31 tests)**
>
> Description : résumé local de l'exécution complète, avec la ligne `31 passed`.  
> Fichier image à insérer : `figure_16_pytest_31_tests.png`  
> Capture à réaliser : dans le terminal VS Code, exécuter `pytest -v` et capturer la sortie où figurent le résumé des 31 tests et le résultat final.

> **Emplacement réservé — Figure 17 : Résultat des tests de sécurité (6 tests)**
>
> Description : exécution isolée du fichier de sécurité avec six résultats réussis.  
> Fichier image à insérer : `figure_17_tests_securite_6.png`  
> Capture à réaliser : dans le terminal VS Code, exécuter `pytest -v tests/test_security.py` et capturer les six états ainsi que le résumé `6 passed`.

## 14. Limites des tests et améliorations possibles

La suite couvre les scénarios demandés, mais son périmètre est celui d'une application pédagogique courte. Les points suivants doivent être pris en compte :

1. **Bornes de la batterie à l'entrée.** X3 teste `validate_level()` directement. Dans `parse_measurement()`, les valeurs de mesure sont vérifiées comme numériques, mais la plage de 0 à 100 n'est pas contrôlée à cet endroit. Un test dédié pourrait envoyer les valeurs 120 et −5 dans un vrai message de S3 puis définir le point de rejet attendu.
2. **Intégration du rejeu.** X4 teste l'objet `ReplayGuard` isolément. `parse_measurement()` ne l'appelle pas ; aucune orchestration complète ne montre actuellement que chaque message reçu passe par ce garde. Une amélioration serait de définir le flux de réception et de tester plusieurs messages séquentiels.
3. **Durée de vie du garde.** Les horodatages du `ReplayGuard` sont stockés dans l'instance en mémoire. Ils ne sont pas persistés entre deux instances ou redémarrages et aucune fenêtre de fraîcheur n'est définie dans le projet.
4. **Authentification.** Le hachage salé masque les identifiants dans le fichier, mais le sel est public dans ce même registre et les identifiants d'exemple sont prévisibles. Aucun MAC, certificat, échange de clés ou mécanisme de protection du transport n'est implémenté.
5. **Validation étendue.** La suite ne couvre pas toutes les formes incorrectes possibles, par exemple un horodatage mal typé, des nombres non finis, une capacité nulle ou une durée invalide dans `update_level()`. Ces comportements devraient être spécifiés avant d'ajouter des tests.
6. **Modèle énergétique simplifié.** Le calcul suppose une conversion directe du bilan en variation d'énergie, sans rendement, pertes, limites de puissance de charge ni vieillissement de la batterie.
7. **Concurrence et exploitation.** Il n'y a pas de tests de charge, de concurrence, de persistance, de réseau, d'interface ni de déploiement. Le workflow est un contrôle continu par tests, pas un pipeline complet de livraison ou de déploiement.
8. **Documentation du squelette.** Le README conserve des formulations indiquant que les tests sont vides et que certaines fonctions sont partielles. Elles ne décrivent plus l'état observé du code et des tests ; une mise à jour documentaire est souhaitable, mais n'a pas été effectuée dans le cadre de ce rapport.

Ces limites ne remettent pas en cause les résultats des cas exécutés ; elles bornent les conclusions que l'on peut en tirer et fournissent des pistes de travail.

## 15. Conclusion

Ce TP illustre comment une application peut être structurée en modules simples, puis vérifiée à plusieurs niveaux. Les tests unitaires contrôlent les règles locales de validation et de calcul ; les tests d'intégration suivent le passage des mesures vers le bilan, la batterie ou les alertes ; les tests de sécurité introduisent des entrées malveillantes ciblées. Pytest automatise l'exécution et rend les résultats visibles.

Les vérifications réalisées sont positives : la suite locale compte 31 réussites sur 31 et le sous-ensemble de sécurité en compte 6 sur 6. De plus, l'exécution distante consultée sur GitHub Actions a terminé avec succès et ses journaux confirment 31 tests réussis sous Python 3.12.16. Ces constats portent sur les versions et le commit précisés dans ce rapport.

Enfin, la réussite de la suite n'équivaut pas à une preuve de sécurité générale. Les limites de X3 et X4, la nature publique du sel, la simplicité des identifiants et l'absence d'authentification cryptographique complète montrent pourquoi il faut analyser la portée de chaque assertion, au-delà de la seule couleur verte du pipeline.

## 16. Lien du dépôt GitHub

Le dépôt du projet est accessible à l'adresse suivante :

**[https://github.com/SirraH-90/smart-energy](https://github.com/SirraH-90/smart-energy)**

Le workflow d'intégration continue est consultable depuis l'onglet **Actions** du dépôt, ou directement à l'adresse de l'exécution vérifiée : [Tests #1 — 31 tests réussis](https://github.com/SirraH-90/smart-energy/actions/runs/47707859428).

---

*Document préparé à partir du code, des tests, de la configuration du workflow et des résultats disponibles au 11 décembre 2026. Les captures listées dans le rapport restent à réaliser et à insérer par l'étudiant(e).*
