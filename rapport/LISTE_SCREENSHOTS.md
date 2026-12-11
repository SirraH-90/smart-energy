# Checklist des captures d'écran

Déposer les captures réelles dans `rapport/screenshots/`, en respectant les noms indiqués. Aucune image n'est incluse ou simulée dans cette checklist. Avant la remise, cocher une case seulement après avoir pris la capture et l'avoir insérée dans le document Word à l'endroit correspondant.

| Fait | Figure | Nom exact du fichier | Où prendre la capture | Section du rapport |
|---|---:|---|---|---|
| [ ] | 1 | `figure_01_architecture.png` | Dans VS Code, ouvrir `docs/contexte_energie_intelligente_v2.png` et capturer le diagramme fourni en entier, ou capturer le schéma final réalisé pour le rapport. | 4. Présentation du système |
| [ ] | 2 | `figure_02_structure_projet.png` | Explorateur de fichiers VS Code, dossiers `energy_app/`, `tests/`, `docs/` et `.github/workflows/` dépliés. | 5. Architecture et organisation |
| [ ] | 3 | `figure_03_module_sensors.png` | Éditeur VS Code sur `energy_app/sensors.py`, fonctions de réception/validation et exceptions visibles. | 7.1. `sensors.py` |
| [ ] | 4 | `figure_04_module_energy.png` | Éditeur VS Code sur `energy_app/energy.py`, fonctions `validate_power`, `compute_balance` et `has_surplus` visibles. | 7.2. `energy.py` |
| [ ] | 5 | `figure_05_module_battery.png` | Éditeur VS Code sur `energy_app/battery.py`, validation, seuil et mise à jour visibles. | 7.3. `battery.py` |
| [ ] | 6 | `figure_06_module_alerts.png` | Éditeur VS Code sur `energy_app/alerts.py`, les deux générateurs d'alerte visibles. | 7.4. `alerts.py` |
| [ ] | 7 | `figure_07_tests_sensors.png` | Éditeur VS Code sur `tests/test_sensors.py`, scénarios S1–S7 visibles. | 8. Tests unitaires |
| [ ] | 8 | `figure_08_tests_energy.png` | Éditeur VS Code sur `tests/test_energy.py`, scénarios E1–E4 visibles. | 8. Tests unitaires |
| [ ] | 9 | `figure_09_tests_battery.png` | Éditeur VS Code sur `tests/test_battery.py`, scénarios B1–B6 visibles. | 8. Tests unitaires |
| [ ] | 10 | `figure_10_tests_alerts.png` | Éditeur VS Code sur `tests/test_alerts.py`, scénarios A1–A4 visibles. | 8. Tests unitaires |
| [ ] | 11 | `figure_11_tests_integration.png` | Éditeur VS Code sur `tests/test_integration.py`, scénarios I1–I4 et leurs assertions visibles. | 9. Tests d'intégration |
| [ ] | 12 | `figure_12_tests_securite.png` | Éditeur VS Code sur `tests/test_security.py`, tests X1–X6 et exceptions attendues visibles ; ne pas exposer de secrets. | 10. Tests de sécurité |
| [ ] | 13 | `figure_13_configuration_tests_yml.png` | Éditeur VS Code sur `.github/workflows/tests.yml`, déclencheurs et étapes du job visibles. | 11. GitHub Actions |
| [ ] | 14 | `figure_14_depot_github.png` | Navigateur sur la page du dépôt, branche `main` et fichiers visibles. | 12. Git et publication |
| [ ] | 15 | `figure_15_resultat_github_actions.png` | GitHub → Actions → workflow « Tests » → exécution #1 ; statut `success` et commit associés visibles. | 13.3. Résultat GitHub Actions |
| [ ] | 16 | `figure_16_pytest_31_tests.png` | Terminal intégré VS Code après `pytest -v`, résumé complet `31 passed` visible. | 13.1. Exécution locale |
| [ ] | 17 | `figure_17_tests_securite_6.png` | Terminal intégré VS Code après `pytest -v tests/test_security.py`, résumé `6 passed` visible. | 13.1. Exécution locale |

## Contrôle avant remise

- [ ] Les 17 captures sont des images réelles prises dans l'environnement indiqué.
- [ ] Chaque fichier porte exactement le nom listé et se trouve dans `rapport/screenshots/`.
- [ ] Les figures sont insérées dans `Rapport_TP_DevOps.docx` aux emplacements numérotés correspondants.
- [ ] Le statut GitHub Actions est lisible et correspond à l'exécution réelle indiquée dans le rapport.
- [ ] Aucune capture ne révèle de mot de passe, jeton, clé privée ou autre secret.
- [ ] Les cases de cette checklist ne sont cochées qu'après insertion et vérification.
