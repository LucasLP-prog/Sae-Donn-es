
import requests
import json
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://portail-api-data.montpellier.fr/ngsi-ld/v1/entities"

def recuperer(type_donnee):
    url = BASE_URL
    params = {"type": type_donnee, "limit": 1000}
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, list):
        raise ValueError("Format de réponse inattendu")
    return data

def valeur(obj, cle):
    champ = obj.get(cle)
    if isinstance(champ, dict):
        return champ.get("value")
    return champ

def pourcentage(disponible, total):
    if disponible is None or not total:
        return None
    return round(disponible * 100 / total, 2)

def main():
    print("Récupération des données Montpellier...")

    parkings = recuperer("OffStreetParking")
    velos = recuperer("BikeHireDockingStation")

    resultat = {
        "date_maj_utc": datetime.now(timezone.utc).isoformat(),
        "parkings_automobiles": [],
        "stations_velos": []
    }

    for p in parkings:
        disponibles = valeur(p, "availableSpotNumber")
        total = valeur(p, "totalSpotNumber")

        resultat["parkings_automobiles"].append({
            "id": p.get("id"),
            "nom": valeur(p, "name"),
            "places_disponibles": disponibles,
            "places_totales": total,
            "pourcentage_libre": pourcentage(disponibles, total)
        })

    for v in velos:
        disponibles = valeur(v, "freeSlotNumber")
        total = valeur(v, "totalSlotNumber")
        adresse = valeur(v, "address") or {}
        nom = adresse.get("streetAddress") if isinstance(adresse, dict) else adresse

        resultat["stations_velos"].append({
            "id": v.get("id"),
            "adresse": nom,
            "places_libres": disponibles,
            "places_totales": total,
            "pourcentage_libre": pourcentage(disponibles, total)
        })

    Path("data").mkdir(exist_ok=True)
    Path("data/donnees.json").write_text(
        json.dumps(resultat, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Collecte terminée !")
    print("Parkings :", len(parkings))
    print("Stations vélos :", len(velos))

if __name__ == "__main__":
    main()
