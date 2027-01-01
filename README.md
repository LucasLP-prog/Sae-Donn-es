# Collecteur de données – Montpellier Métropole

Ce projet récupère les données des parkings automobiles et des stations vélos de l'API de Montpellier Métropole. GitHub Actions exécute la collecte automatiquement toutes les heures : votre ordinateur n'a pas besoin de rester allumé.

## Fichiers
- `main.py` : collecte et organise les données.
- `data/donnees.json` : résultat de la dernière collecte.
- `.github/workflows/collecte.yml` : planification GitHub Actions.
- `requirements.txt` : dépendances Python.

## Installation sur GitHub
1. Connectez-vous sur https://github.com.
2. Créez un nouveau dépôt (par exemple `donnees-montpellier`). Vous pouvez le mettre en privé ou public.
3. Envoyez dans ce dépôt tous les fichiers et dossiers de cette archive, en conservant exactement leur emplacement.
4. Dans GitHub, ouvrez **Settings → Actions → General**. Vérifiez que les actions sont autorisées.
5. Ouvrez l'onglet **Actions**, sélectionnez « Mise à jour des données de Montpellier », puis **Run workflow** pour lancer un premier essai.
6. Ouvrez le dossier `data` : le fichier `donnees.json` doit apparaître après une exécution réussie.

## Fréquence
La planification est `17 * * * *` : une fois par heure, à la minute 17 en UTC. GitHub peut parfois démarrer une tâche planifiée avec du retard, notamment en période de forte charge. Les tâches planifiées sont exécutées depuis la branche par défaut du dépôt.

## Format des données
Le fichier JSON contient :
- `date_maj_utc` : date et heure de collecte en UTC ;
- `parkings_automobiles` : places disponibles, capacité totale et pourcentage libre ;
- `stations_velos` : places libres, capacité totale et pourcentage libre.

Le fichier contient le dernier relevé, pas l'historique de tous les relevés. Pour conserver un historique, il faudra ajouter une archive horodatée à chaque exécution.

## Lancer sur votre ordinateur (facultatif)
```bash
pip install -r requirements.txt
python main.py
```
