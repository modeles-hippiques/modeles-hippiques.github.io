"""Dit s'il faut fabriquer les images du Quinté+ : « AAAA-MM-JJ RxCy » si les listes sont publiées, la course pas partie
et les images absentes ; rien sinon.  Usage : python pret.py <branche pronostics> <site> [jour]"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

donnees, site = Path(sys.argv[1]), Path(sys.argv[2])
ici = datetime.now(ZoneInfo("Europe/Paris"))
essai = sys.argv[3] if len(sys.argv) > 3 else None
jour = essai or f"{ici:%Y-%m-%d}"
f = donnees / jour / "jour.json"
c = next((c for c in json.loads(f.read_text())["courses"] if c.get("quinte")), None) if f.exists() else None
if c and re.fullmatch(r"R\d+C\d+", c["id"]) and (donnees / jour / f"{c['id']}.json").exists() and (c.get("prono") or {}).get("modeles") \
        and (essai or (ici < datetime.fromisoformat(c["depart"]) and not (site / "quinte" / jour / "listes.json").exists())):
    print(jour, c["id"])
