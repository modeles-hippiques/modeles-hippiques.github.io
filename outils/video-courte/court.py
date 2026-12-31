"""Version courte (YouTube Shorts, moins d'une minute) de la vidéo du Quinté+.

python court.py <branche pronostics> <racine du site> <dossier de la voix> <dossier de sortie> --jour AAAA-MM-JJ [--course RxCy] [--exemple]

Ne modifie rien dans outils/video-quinte : relit son scénario (textes.py), sa présentation (scene.html), sa voix et son montage,
garde cinq scènes et resserre l'image pour que les boutons et le titre de YouTube ne cachent rien.
Écrit short.mp4, couverture.jpg, texte.txt, plan.json.
"""
import argparse
import json
import os
import subprocess as sp
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Zone libre : YouTube pose ses boutons à droite et le titre en bas. Le bandeau du site passe au-dessus du titre.
CSS = """#h2{display:none}#ba{inset:auto 0 370px;height:84px}#co{left:56px;right:150px;bottom:454px;gap:32px}
.qt{font-size:170px}.qo{font-size:66px}.q4>div{min-height:236px}.q4 b{font-size:142px}.q8>div{min-height:176px}.q8 b{font-size:100px}
body::after{content:"";position:absolute;inset:auto 0 0;height:370px;background:#0b3627}"""


def court(P, dire, liste):
    S = P["scenes"]
    un = lambda g: next((s for s in S if s["genre"] == g), None)  # noqa: E731
    titre, tab, fin = un("titre"), un("tableau"), un("fin")
    chevaux = [s for s in S if s["genre"] == "cheval"]
    sur = next((s for s in chevaux if any(e[1] == "Le plus sûr" for e in s["etiquettes"])), chevaux[0])
    titre["lignes"] = titre["lignes"][:1]
    titre["sous"] = f"Nos {len(chevaux)} chevaux, du plus fort au moins fort."
    # le plus sûr : un pour, un contre, et toujours le risque de faute ou l'incident (demande du Dr)
    sur["pour"], alertes = sur["pour"][:1], [t for t in sur["contre"][1:] if t.startswith(("Risque de faute", "Sa dernière course"))]
    sur["contre"] = sur["contre"][:1] + alertes
    sur["lignes"][0] = "Le plus sûr : " + sur["lignes"][0][0].lower() + sur["lignes"][0][1:]
    # une seule surprise ou un seul tocard, avec sa phrase entière
    rep = next((s for t in ("surprise", "tocard") for s in S if s["genre"] == "reperes" and t in s["titre"].lower() and s["chevaux"]
                and s["chevaux"][0][2][0][0] in ("su", "tk")), None)
    scenes = [titre, sur]
    if rep:
        k = rep["chevaux"][0][2][0][0]
        rep.update(titre="La surprise" if k == "su" else "Le tocard", chevaux=rep["chevaux"][:1], lignes=rep["lignes"][:1], note="")
        rep.pop("vide", None)
        scenes.append(rep)
    danger = [c[0] for c in tab["haut"] + tab["bas"] if any(m[0] == "al" for m in c[3])]
    li = [f"Nos {len(chevaux)} chevaux, du plus fort au moins fort : " + ", ".join(f"le {c[0]}" for c in tab["haut"] + tab["bas"]) + "."]
    if danger:
        li[0] += " Attention au risque de faute pour " + liste([f"le {n}" for n in danger]) + "."
    if tab["remp"]:
        li.append("En cas de non-partant : " + ", puis ".join(f"le {c[0]}" for c in tab["remp"]) + ".")
    tab.update(lignes=[dire(x) for x in li], hors=[], reste=[], titre="Nos chevaux")
    fin["lignes"] = ["Le pour et le contre de chaque cheval sont sur notre site, gratuit.",
                     "Aucun gain n'est promis. Jouer comporte des risques, et c'est interdit aux mineurs."]
    return {"meta": P["meta"], "scenes": scenes + [tab, fin]}


def texte(m, exemple):
    q, lieu = m["quand"], m["lieu"]
    titre = f"Quinté+ du {q} à {lieu} : nos {m['k']} chevaux avant la course"
    assert len(titre) <= 100, titre
    return f"""TITRE
{titre}

DESCRIPTION
{"Exemple refait après la course. " if exemple else ""}Quinté+ du {q}, {lieu}, départ {m['heure']}.
Nos {m['k']} chevaux, du plus fort au moins fort : {", ".join(map(str, m['resume']))}.

Le pour et le contre de chaque cheval, les listes de tous nos modèles et les arrivées sont sur notre site, gratuit et sans abonnement : modeles-hippiques.github.io (lien sur la page de la chaîne).

Projet de recherche indépendant, sans lien avec le PMU, France Galop ou LeTROT. Nous publions aussi nos erreurs. Voix de synthèse.
Aucun gain n'est promis. Les jeux d'argent sont interdits aux mineurs et comportent des risques : endettement, isolement, dépendance. En France, Joueurs Info Service : 09 74 75 13 13 (appel non surtaxé).

#Quinté #CoursesHippiques #Shorts
"""


def main():
    p = argparse.ArgumentParser()
    for x in ("donnees", "site", "voix", "sortie"):
        p.add_argument(x, type=Path)
    p.add_argument("--jour", default=f"{datetime.now(ZoneInfo('Europe/Paris')):%Y-%m-%d}"), p.add_argument("--course"), p.add_argument("--exemple", action="store_true")
    p.add_argument("--pret", action="store_true", help="dit seulement s'il y a une vidéo à faire : PRET et l'heure de départ")
    a = p.parse_args()
    outil = (a.site / "outils" / "video-quinte").resolve()
    sys.path.insert(0, str(outil))
    import fabriquer as F
    from textes import dire, liste, scenario
    J = a.donnees / a.jour
    if not (J / "jour.json").exists():
        raise SystemExit("Programme du jour pas encore publié.")
    c = next((c for c in F.lire(J / "jour.json")["courses"] if (c["id"] == a.course if a.course else c.get("quinte"))), None)
    if not c or c.get("annulee") or not c.get("prono") or not (J / "conseil" / f"{c['id']}.json").exists():
        raise SystemExit("Pas encore de conseil pour le Quinté.")
    if not a.exemple and datetime.now(ZoneInfo("Europe/Paris")) >= datetime.fromisoformat(c["depart"]):
        raise SystemExit("Course partie : pas de vidéo après le départ (ou --exemple).")
    if a.pret:
        return print("PRET", c["depart"])
    a.sortie.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        sp.run(["node", str(outil.parent / "images-quinte" / "images_quinte.cjs"), str(J / f"{c['id']}.json"), str(t / "quinte")], check=True, timeout=180)
        P = court(scenario(c, F.lire(J / "conseil" / f"{c['id']}.json"), F.lire(t / "quinte" / "listes.json"), avertissement="exemple" if a.exemple else ""), dire, liste)
        duree = F.voix(P["scenes"], a.voix, t / "voix.wav")
        if duree >= 60:
            raise SystemExit(f"Trop long : {duree:.0f} s")
        (t / "plan.json").write_text(json.dumps(P, ensure_ascii=False), encoding="utf-8")
        s = (outil / "scene.html").read_text(encoding="utf-8")
        assert s.count("</style>") == 1 and "<link" in s
        s = s.replace("<link", f'<base href="{outil.as_uri()}/"><link', 1).replace("</style>", CSS + "</style>")
        (t / "scene.html").write_text(s, encoding="utf-8")
        sp.run(["node", str(outil / "film.cjs"), str(t / "plan.json"), str(t / "images")], check=True, timeout=900,
               env={**os.environ, "SCENE": os.path.relpath(t / "scene.html", outil)})
        F.monter(P, t, a.sortie / "short.mp4")
        (a.sortie / "couverture.jpg").write_bytes((t / "images/00/00000.jpg").read_bytes())
        (a.sortie / "plan.json").write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8")
    (a.sortie / "texte.txt").write_text(texte(P["meta"], a.exemple), encoding="utf-8")
    print(f"{a.jour} {c['id']} : {duree:.0f} s")
    for s in P["scenes"]:
        print(f"[{s['genre']} {s['duree']} s]", *s["lignes"])


if __name__ == "__main__":
    main()
