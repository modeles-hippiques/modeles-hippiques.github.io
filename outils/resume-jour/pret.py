"""Dit s'il faut fabriquer le résumé : écrit le jour si matin.json est publié aujourd'hui et le résumé absent ; rien sinon.
Usage : python pret.py <branche pronostics> <site>"""
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
donnees, site = Path(sys.argv[1]), Path(sys.argv[2])
ici = datetime.now(ZoneInfo("Europe/Paris"))
jour = f"{ici:%Y-%m-%d}"
if ici.hour < 15 and all((donnees / jour / f).exists() for f in ("matin.json", "jour.json")) and not (site / "resume" / jour / "info.json").exists():
    print(jour)
