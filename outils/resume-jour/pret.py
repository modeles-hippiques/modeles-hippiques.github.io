"""Dit quel bilan fabriquer : écrit le jour des courses (hier ou aujourd'hui) quand toutes ses courses sont arrivées et le bilan absent.
Une arrivée qui manque ne bloque pas tout : on part 2 h 30 après le dernier départ s'il en manque 2 au plus, sinon le lendemain à 10 h 45.
Usage : python pret.py <branche pronostics> <site> [heure de contrôle, ISO]"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

DEPUIS = "2026-12-29"


def pret(j, ici):
    c = [x for x in j["courses"] if x.get("suivie") and not x.get("annulee")]
    if not any((x.get("prono") or {}).get("modeles") for x in c):
        return False
    dernier = max(datetime.fromisoformat(x["depart"]) for x in c)
    if ici <= dernier:
        return False
    manque = sum(len(x.get("arrivee") or []) < (5 if x["prono"].get("partants", 99) > 10 else 3) for x in c if (x.get("prono") or {}).get("modeles"))
    lendemain = (dernier + timedelta(days=1)).replace(hour=10, minute=45)
    return manque == 0 or (manque <= 2 and ici >= dernier + timedelta(hours=2, minutes=30)) or ici >= lendemain


if __name__ == "__main__":
    donnees, site = Path(sys.argv[1]), Path(sys.argv[2])
    ici = datetime.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else datetime.now(ZoneInfo("Europe/Paris"))
    for n in (1, 0):
        jour = f"{ici - timedelta(days=n):%Y-%m-%d}"
        f = donnees / jour / "jour.json"
        if jour >= DEPUIS and f.exists() and not (site / "resume" / jour / "info.json").exists() and pret(json.loads(f.read_text(encoding="utf-8")), ici):
            print(jour)
            break
