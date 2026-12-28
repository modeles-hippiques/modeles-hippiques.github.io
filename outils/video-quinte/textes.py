"""Écrit le scénario de la vidéo du Quinté+ à partir des conseils publiés (branche « pronostics »).

Règles du projet : aucun modèle désigné meilleur ; jamais un « pour » sans « contre » ; « non retenu » = aucun modèle ;
ni cote chiffrée, ni rapport, ni gain promis. Rien n'est inventé : chaque phrase vient du fichier publié ou d'un compte fait dessus.
"""
import re
from datetime import date

REF = "Notre liste de référence"
JOURS = "lundi mardi mercredi jeudi vendredi samedi dimanche".split()
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
ORD = {1: "premier", 2: "deuxième", 3: "troisième", 4: "quatrième", 5: "cinquième", 6: "sixième", 7: "septième", 8: "huitième",
       9: "neuvième", 10: "dixième", 11: "onzième", 12: "douzième", 13: "treizième", 14: "quatorzième", 15: "quinzième",
       16: "seizième", 17: "dix-septième", 18: "dix-huitième"}


def date_longue(j):
    d = date.fromisoformat(j)
    return f"{JOURS[d.weekday()]} {'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]}"


def nom_propre(n):
    """LUCRECE D'HAUFOR -> Lucrece d'Haufor."""
    n = re.sub(r"[^\W\d_]+", lambda m: m[0].capitalize(), n.lower())
    n = re.sub(r"\b(De|Du|Des|D|L|Le|La|Les|Et|En|Au|Aux)\b", lambda m: m[0].lower(), n)
    return n[:1].upper() + n[1:]


def dire(t):
    """Texte lu par la voix : sans parenthèses ni abréviations."""
    t = re.sub(r"\s*\([^)]*\)", "", t)
    t = t.replace("Quinté+", "Quinté plus").replace("« ", "").replace(" »", "")
    t = re.sub(r"\b1re\b", "première", t)
    t = re.sub(r"\b(\d+)(?:er|e)\b", lambda m: ORD.get(int(m[1]), m[0]), t)
    t = re.sub(r"(\d) h 00\b", r"\1 heures", t)
    t = re.sub(r"(\d) h (\d+)", r"\1 heures \2", t)
    t = re.sub(r"(\d) (\d{3}) m\b", r"\1\2 mètres", t)
    t = re.sub(r"(\d) m\b", r"\1 mètres", t)
    return re.sub(r"(\d),(\d+) kg", r"\1 virgule \2 kilos", t).replace(" kg", " kilos")


def liste(l):
    l = [str(x) for x in l]
    return l[0] if len(l) == 1 else ", ".join(l[:-1]) + " et " + l[-1]


def contre(x, chevaux):
    """Même repli que la page Conseils quand aucun « contre » n'est publié."""
    d = [r for r in x["der"] if r not in ("?", "non connu")]
    n, k = len(d), sum(bool(re.fullmatch(r"[1-5](er|e)", r)) for r in d)
    if n >= 3 and k / n <= .4:
        return f"Résultats récents irréguliers : {'jamais' if not k else 'une seule fois' if k == 1 else f'{k} fois'} dans les 5 premiers en {n} courses."
    m = sum(y["p"] > x["p"] for y in chevaux)
    if m:
        return f"Aucun point faible net, mais {f'{m} chevaux ont' if m > 1 else 'un cheval a'} une meilleure chance selon nos calculs."
    return "Aucun point faible net dans nos données."


def faute(x):
    """La phrase publiée « Risque de faute élevé » (trot, 30 chances sur 100 ou plus), ou None."""
    return next((t for t in x["contre"] if t.startswith("Risque de faute élevé")), None)


def incident(x, disc):
    """Obstacle : aucun risque de chute n'est calculé ; on signale seulement un fait publié sur la dernière course."""
    if disc.startswith(("trot", "plat")):
        return None
    return next((t for t in x.get("savoir", []) if t.startswith("Sa dernière course s'est terminée par")), None)


def scenario(c, A, maximum=8, avertissement=""):
    """c : la course dans jour.json ; A : conseil/RxCy.json. Renvoie {"meta", "scenes"}."""
    j, np = A["date"], set(c.get("np") or [])
    listes = [(REF, c["prono"]["nos"] + c["prono"].get("suite", []))]
    listes += [(m, l) for m, l, *_ in c["prono"].get("modeles", []) if not m.startswith("Le public")]
    nb, H = len(listes), []
    for x in A["chevaux"]:
        if x["n"] not in np:
            H.append({**x, "voix": sum(x["n"] in l for _, l in listes)})
    H.sort(key=lambda x: -x["p"])
    tetes = [x for x in H if x["voix"]][:maximum]
    pris = {x["n"] for x in tetes}
    autres = [x for x in H if x["voix"] and x["n"] not in pris]
    aucun = [x["n"] for x in H if not x["voix"]]  # du plus fort au moins fort, jamais par numéro (règle du Dr)
    top, h = A["top"], c["depart"][11:16].replace(":", " h ")
    quand, lieu = date_longue(j), c["lieu"]
    dist = f"{c['dist']:,}".replace(",", " ")
    partants = len(H)
    S = []

    def scene(genre, lignes, **k):
        S.append({"genre": genre, "lignes": [dire(t) for t in lignes], **k})

    if avertissement:
        scene("avis", [avertissement], titre="Exemple", texte=avertissement)
    scene("titre", [f"Quinté+ du {quand}, à {lieu}.", f"Le pour et le contre de nos {len(tetes)} premiers chevaux, avant la course."],
          titre="Le Quinté+ en vidéo", quand=quand[0].upper() + quand[1:], ou=f"{lieu}, départ {h}",
          sous=f"Le pour et le contre de nos {len(tetes)} premiers chevaux")
    p1 = tetes[0]
    if top == 5 and len(A["chevaux"]) > 10 and p1["p"] >= 75:
        t, avis = "Course plutôt lisible", f"Le {p1['n']} se détache, avec {p1['p']} chances sur 100 de finir dans les {top} premiers."
    elif top == 5 and len(A["chevaux"]) > 10 and p1["p"] < 60:
        t, avis = "Course ouverte", f"Aucun cheval ne se détache. Même le plus sûr n'a que {p1['p']} chances sur 100 de finir dans les {top} premiers."
    else:
        t, avis = "La course", f"Le plus sûr est le {p1['n']}, avec {p1['p']} chances sur 100 de finir dans les {top} premiers."
    disc = c["disc"][0].upper() + c["disc"][1:]
    abs_ = f"Non-partant : {liste(sorted(np))}." if np else ""
    scene("course", [f"{disc}, {dist} m, {partants} partants. {abs_}", ("" if t == "La course" else t + ". ") + avis],
          titre=t, faits=[disc, f"{dist} m", f"{partants} partants"] + ([abs_] if np else []), texte=avis)

    bases = {b["n"]: b["solide"] for b in A.get("bases") or []}
    for i, x in enumerate(tetes):
        pour = x["pour"][:2] or ["Aucun point fort net dans nos données."]
        # demande du Dr (28/12/2026) : le risque de faute est toujours montré et lu, même si un autre « contre » passe avant
        risque, chute = faute(x), incident(x, c["disc"])
        cont = x["contre"][:2] or ([] if chute else [contre(x, A["chevaux"])])
        for t in (risque, chute):
            if t and t not in cont:
                cont = cont[:1] + [t]
        et = []
        if i == 0:
            et.append("Le plus sûr")
        if x["n"] in bases:
            et.append("Base solide" if bases[x["n"]] else "Base possible")
        alerte = ["Risque de faute"] if risque else ["Incident à sa dernière course"] if chute else []
        if x.get("signe") == "outsider":
            et.append("Surprise possible")
        if x.get("signe") == "prudence":
            et.append("Prudence")
        sig = [[s, t] for n, s, t in A.get("signes") or [] if n == x["n"]]
        bas = lambda t: (t if re.match(r"\d", t) else t[0].lower() + t[1:]).replace(" : ", ", ")  # noqa: E731
        scene("cheval", [f"Le {x['n']}, {nom_propre(x['nom'])}. {x['p']} chances sur 100.",
                         "Pour : " + bas(pour[0]), "Contre : " + bas(cont[0])] + [("Attention : " if t == risque else "À savoir : ") + bas(t) for t in cont[1:] if t in (risque, chute)],
              alerte=alerte,
              n=x["n"], nom=nom_propre(x["nom"]), p=x["p"], top=top, i=i + 1, nb=len(tetes), etiquettes=et, signes=sig,
              voix=f"Retenu par nos {nb} modèles" if x["voix"] == nb else f"Retenu par {x['voix']} modèle{'s' if x['voix'] > 1 else ''} sur {nb}",
              pour=pour, contre=cont)

    if A.get("bases") is not None:
        if not bases:
            t, tx = "Pas de base sûre", "Aucun cheval n'est assez sûr pour être gardé dans toutes les combinaisons."
        elif all(bases.values()):
            t = "Deux bases solides" if len(bases) > 1 else "Une base solide"
            tx = "Ce genre de cheval finit dans les 5 premiers 3 fois sur 4."
        else:
            t, tx = "Une base possible, plus fragile", "Ce genre de cheval finit dans les 5 premiers 6 fois sur 10."
        qui = [x for x in tetes if x["n"] in bases]
        nums = f" : le {liste([x['n'] for x in qui]).replace(' et ', ' et le ')}" if qui else ""
        scene("base", [t + nums + ".", tx], titre=t, chevaux=[[x["n"], nom_propre(x["nom"]), x["p"]] for x in qui], texte=tx,
              note="Une base est un cheval gardé dans toutes les combinaisons.")
    l, blocs = [], []
    le = lambda q: "le " + liste([x["n"] for x in q]).replace(", ", ", le ").replace(" et ", " et le ")  # noqa: E731
    large, peu = [x for x in autres if x["voix"] >= nb / 2], [x for x in autres if x["voix"] < nb / 2]
    if large:
        l.append(f"Au moins la moitié de nos modèles gardent aussi {le(large)}.")
        blocs.append(["Gardés aussi par au moins la moitié des modèles", [[x["n"], x["voix"]] for x in large]])
    if peu:
        l.append(f"{'Un seul modèle garde' if len(peu) == 1 and peu[0]['voix'] == 1 else 'Quelques modèles seulement gardent'} {le(peu)}.")
        blocs.append(["Gardés par quelques modèles seulement", [[x["n"], x["voix"]] for x in peu]])
    if aucun:
        l.append("Aucun modèle ne garde le " + liste(aucun).replace(", ", ", le ").replace(" et ", " et le ") + ".")
        blocs.append(["Gardés par aucun modèle", [[n, 0] for n in aucun]])
    danger = [x for x in H if x["n"] not in pris and faute(x)]
    if danger:
        t = "Risque de faute élevé " + ("aussi pour" if any(faute(x) for x in tetes) else "pour")
        l.append(f"{t} {le(danger)}.")
        blocs.append([t, [[x["n"], -1] for x in danger]])
    if l:
        scene("autres", l, titre="Et les autres ?", blocs=blocs, nb=nb)
    danger = [x["n"] for x in tetes if faute(x)]
    scene("resume", [f"En résumé, nos {len(tetes)} chevaux, du plus sûr au moins sûr : {', '.join('le ' + str(x['n']) for x in tetes)}.",
                     (f"Attention au risque de faute pour {le([x for x in tetes if x['n'] in danger])}. " if danger else "") + "À vous de choisir."],
          titre="En résumé", danger=danger, chevaux=[[x["n"], nom_propre(x["nom"]), x["p"]] for x in tetes], top=top)
    scene("fin", ["Toutes les listes de nos modèles sont sur le site, gratuit et sans abonnement.",
                  "Aucun gain n'est promis. Jouer comporte des risques, et c'est interdit aux mineurs."])
    meta = {"date": j, "id": c["id"], "lieu": lieu, "heure": h, "depart": c["depart"], "quand": quand, "nb": nb, "k": len(tetes),
            "publie": c["prono"]["publie"][11:16].replace(":", " h "), "resume": [x["n"] for x in tetes]}
    return {"meta": meta, "scenes": S}
