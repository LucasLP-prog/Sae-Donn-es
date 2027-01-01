import os
import json
import requests
from datetime import datetime, timezone

# API de Montpellier
BASE_URL = "https://portail-api-data.montpellier.fr/ngsi-ld/v1/entities"

# Types de données à récupérer
TYPES_DONNEES = {
    "parkings_automobiles": "OffStreetParking",
    "stations_velos": "BikeHireDockingStation"
}


def recuperer_donnees(type_donnee):
    """Récupère les données d'un type depuis l'API."""
    url = BASE_URL

    reponse = requests.get(
        url,
        params={
            "type": type_donnee,
            "limit": 1000
        },
        headers={"Accept": "application/ld+json"},
        timeout=30
    )

    reponse.raise_for_status()
    return reponse.json()


def main():
    # Récupération des deux catégories
    resultat = {
        "date_maj_utc": datetime.now(timezone.utc).isoformat(),
        "parkings_automobiles": recuperer_donnees(
            TYPES_DONNEES["parkings_automobiles"]
        ),
        "stations_velos": recuperer_donnees(
            TYPES_DONNEES["stations_velos"]
        )
    }

    # Création du dossier data s'il n'existe pas
    os.makedirs("data", exist_ok=True)

    # Nom au format année-mois-jour_heure-minutes
    horodatage = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M")
    nom_fichier = f"data/collecte_{horodatage}.json"

    # Éviter d'écraser un fichier si deux collectes ont lieu la même minute
    if os.path.exists(nom_fichier):
        numero = 2
        while os.path.exists(f"data/collecte_{horodatage}_{numero}.json"):
            numero += 1
        nom_fichier = f"data/collecte_{horodatage}_{numero}.json"

    # Enregistrement du nouveau relevé
    with open(nom_fichier, "w", encoding="utf-8") as fichier:
        json.dump(
            resultat,
            fichier,
            ensure_ascii=False,
            indent=2
        )

    print(f"Nouvelle collecte enregistrée : {nom_fichier}")
    print(
        "Parkings récupérés :",
        len(resultat["parkings_automobiles"])
    )
    print(
        "Stations vélo récupérées :",
        len(resultat["stations_velos"])
    )


if __name__ == "__main__":
    main()
