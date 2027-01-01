import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

PARKING_URL = "https://portail-api-data.montpellier3m.fr/offstreetparking?limit=1000"
BIKE_URL = "https://portail-api-data.montpellier3m.fr/bikestation?limit=1000"
OUTPUT_DIR = Path("data")
OUTPUT_FILE = OUTPUT_DIR / "donnees.json"
TIMEOUT = 30


def valeur(objet, cle, defaut=None):
    """Lit une propriété NGSI-LD de la forme { 'value': ... }."""
    champ = objet.get(cle, defaut)
    if isinstance(champ, dict) and "value" in champ:
        return champ["value"]
    return champ


def get_json(url):
    reponse = requests.get(
        url,
        headers={"Accept": "application/json"},
        timeout=TIMEOUT,
    )
    reponse.raise_for_status()
    contenu = reponse.json()
    if not isinstance(contenu, list):
        raise ValueError(f"Réponse inattendue depuis {url}: une liste était attendue.")
    return contenu


def pourcentage(disponibles, total):
    if total is None or total <= 0 or disponibles is None:
        return None
    return round(disponibles * 100 / total, 2)


def extraire_parkings(donnees):
    resultats = []
    for element in donnees:
        disponibles = valeur(element, "availableSpotNumber")
        total = valeur(element, "totalSpotNumber")
        nom = valeur(element, "name", "Nom inconnu")
        resultats.append({
            "id": element.get("id"),
            "nom": nom,
            "places_disponibles": disponibles,
            "places_totales": total,
            "pourcentage_libre": pourcentage(disponibles, total),
        })
    return resultats


def extraire_stations_velo(donnees):
    resultats = []
    for element in donnees:
        disponibles = valeur(element, "freeSlotNumber")
        total = valeur(element, "totalSlotNumber")
        adresse = valeur(element, "address", {}) or {}
        if isinstance(adresse, dict):
            nom = adresse.get("streetAddress", "Adresse inconnue")
        else:
            nom = str(adresse)
        resultats.append({
            "id": element.get("id"),
            "adresse": nom,
            "places_libres": disponibles,
            "places_totales": total,
            "pourcentage_libre": pourcentage(disponibles, total),
        })
    return resultats


def main():
    print("Récupération des données de Montpellier Métropole…")
    parkings = extraire_parkings(get_json(PARKING_URL))
    velos = extraire_stations_velo(get_json(BIKE_URL))

    resultat = {
        "date_maj_utc": datetime.now(timezone.utc).isoformat(),
        "source": "portail-api-data.montpellier3m.fr",
        "parkings_automobiles": parkings,
        "stations_velos": velos,
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(resultat, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Terminé : {len(parkings)} parkings et {len(velos)} stations vélos.")
    print(f"Fichier enregistré : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
