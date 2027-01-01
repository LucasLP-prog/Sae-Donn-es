
import requests
import json
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://portail-api-data.montpellier.fr/ngsi-ld/v1/entities"

def recuperer(type_donnee):
    response = requests.get(
        BASE_URL,
        params={"type": type_donnee, "limit": 1000},
        timeout=30
    )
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

    date_collecte = datetime.now(timezone.utc).isoformat()

    resultat = {
        "date_maj_utc": date_collecte,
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

    dossier = Path("data")
    dossier.mkdir(exist_ok=True)

    # Enregistrer le dernier relevé
    Path("data/donnees.json").write_text(
        json.dumps(resultat, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    # Charger l'historique existant
    fichier_historique = Path("data/historique.json")

    if fichier_historique.exists():
        historique = json.loads(fichier_historique.read_text(encoding="utf-8"))
    else:
        historique = []

    # Ajouter le nouveau relevé sans supprimer les anciens
    historique.append(resultat)

    fichier_historique.write_text(
        json.dumps(historique, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Collecte terminée !")
    print("Parkings :", len(parkings))
    print("Stations vélos :", len(velos))
    print("Nombre total de relevés :", len(historique))

if __name__ == "__main__":
    main()
