"""Écrit le scénario de la vidéo du Quinté+ à partir des conseils publiés (branche « pronostics »).

Règles du projet : aucun modèle désigné meilleur ; jamais un « pour » sans « contre » ; « non retenu » = aucun modèle ;
ni cote chiffrée, ni rapport, ni gain promis. Depuis le 30/12/2026 (demande du Dr) : surprises, signes de préparation, tocards et
remplaçants « en cas de non-partant », avec les mêmes données que l'image du Quinté+ (listes.json de images_quinte.cjs). Rien n'est inventé : chaque phrase vient du fichier publié ou d'un compte fait dessus.
"""
import re
from datetime import date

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
    n = re.sub(r"\s*\([^)]*\)", "", n)
    n = re.sub(r"[^\W\d_]+", lambda m: m[0].capitalize(), n.lower())
    n = re.sub(r"\b(De|Du|Des|D|L|Le|La|Les|Et|En|Au|Aux)\b", lambda m: m[0].lower(), n)
    return n[:1].upper() + n[1:]


def dire(t):
    """Texte lu par la voix : sans parenthèses ni abréviations."""
    t = re.sub(r"\s*\([^)]*\)", "", t)
    t = t.replace(" + ", " et ").replace("Quinté+", "Quinté plus").replace("« ", "").replace(" »", "")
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


def scenario(c, A, F, avertissement=""):
    """c : la course dans jour.json ; A : conseil/RxCy.json ; F : listes.json de l'image du Quinté+. Renvoie {"meta", "scenes"}."""
    j, np = A["date"], set(c.get("np") or []) | set(c.get("npr") or [])
    p, nb, compte = c["prono"], len(F["M"]), dict(F["V"])
    X = {x["n"]: {**x, "voix": compte.get(x["n"], 0)} for x in A["chevaux"]}
    H = [x for n, x in X.items() if n not in np]
    huit, remp = [n for n, _ in F["V"][:8]], [n for n in F["remp"] if n not in np]
    partis, remplace = [n for n in huit if n in np], []
    huit = [n for n in huit if n not in np]
    while partis[len(remplace):] and remp:                   # non-partant déjà connu : le remplaçant prend la place
        remplace.append((partis[len(remplace)], remp[0]))
        huit.append(remp.pop(0))
    tetes, pris = [X[n] for n in huit], set(huit)
    sur = max((x for x in H if x["voix"]), key=lambda x: x["p"])
    surprises, profils = ([n for n in F[k] if n not in np and n in X] for k in ("surprise", "profils"))
    tocards = [n for n in F["tocards"] if n not in np and n in X]
    prudence = [z for z in F["prudence"] if z[0] not in np]
    signes = [z for z in F["signes"] if z[0] not in np and z[0] in X]
    le = lambda q: "le " + liste(q).replace(", ", ", le ").replace(" et ", " et le ")  # noqa: E731

    def marques(n):
        """Étiquettes de l'image du Quinté+, dans le même ordre : [classe, texte]."""
        return [[k, t] for k, t, l in (("tk", "Tocard", tocards), ("su", "Surprise", surprises), ("pf", "2 profils", profils),
                                       ("pd", "Prudence", [z[0] for z in prudence])) if n in l] + ([["al", "Risque de faute"]] if faute(X[n]) else [])

    top, h = A["top"], c["depart"][11:16].replace(":", " h ")
    quand, lieu = date_longue(j), c["lieu"]
    dist = f"{c['dist']:,}".replace(",", " ")
    partants = len(H)
    S = []

    def scene(genre, lignes, **k):
        S.append({"genre": genre, "lignes": [dire(t) for t in lignes], **k})

    # accord du Dr (31/12/2026) : les chevaux dès la première image et les premiers mots ; cette image sert aussi de couverture au Reel
    quatre = [x["n"] for x in tetes[:4]]
    scene("titre", [f"{le(quatre)[0].upper() + le(quatre)[1:]} : nos {len(quatre)} premiers chevaux pour le Quinté+, à {lieu}, départ {h}.",
                    f"Voici le pour et le contre de nos {len(tetes)} chevaux, avant la course."],
          titre="Quinté+", quand=quand[0].upper() + quand[1:], ou=f"{lieu}, départ {h}", exemple=bool(avertissement),
          cases=[[x["n"], nom_propre(x["nom"])] for x in tetes], sous=f"Nos {len(tetes)} chevaux, du plus fort au moins fort. Le pour et le contre de chacun.")
    if avertissement:
        scene("avis", [avertissement], titre="Exemple", texte=avertissement)
    p1 = sur
    if top == 5 and len(A["chevaux"]) > 10 and p1["p"] >= 75:
        t, avis = "Course plutôt lisible", f"Le {p1['n']} se détache, avec {p1['p']} chances sur 100 de finir dans les {top} premiers."
    elif top == 5 and len(A["chevaux"]) > 10 and p1["p"] < 60:
        t, avis = "Course ouverte", f"Aucun cheval ne se détache. Même le plus sûr n'a que {p1['p']} chances sur 100 de finir dans les {top} premiers."
    else:
        t, avis = "La course", f"Le plus sûr est le {p1['n']}, avec {p1['p']} chances sur 100 de finir dans les {top} premiers."
    disc = c["disc"][0].upper() + c["disc"][1:]
    abs_ = f"Non-partant : {liste(sorted(np))}." if np else ""
    for n, q in remplace:
        abs_ += f" Le {q} remplace le {n}."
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
        if x["n"] == sur["n"]:
            et.append(["", "Le plus sûr"])
        if x["n"] in bases:
            et.append(["", "Base solide" if bases[x["n"]] else "Base possible"])
        et += [m for m in marques(x["n"]) if m[0] != "al"]
        alerte = ["Risque de faute"] if risque else ["Incident à sa dernière course"] if chute else []
        sig = [["+" if s else "-", f"{t} · {'plutôt favorable' if s else 'à se méfier'}"] for n, s, t in signes if n == x["n"]]
        bas = lambda t: (t if re.match(r"\d", t) else t[0].lower() + t[1:]).replace(" : ", ", ")  # noqa: E731
        scene("cheval", [f"Le {x['n']}, {nom_propre(x['nom'])}. {x['p']} chances sur 100.",
                         "Pour : " + bas(pour[0]), "Contre : " + bas(cont[0])] + [("Attention : " if t == risque else "À savoir : ") + bas(t) for t in cont[1:] if t in (risque, chute)],
              alerte=alerte,
              n=x["n"], nom=nom_propre(x["nom"]), p=x["p"], top=top, i=i + 1, nb=len(tetes), etiquettes=et, signes=sig,
              voix=f"Retenu par nos {nb} modèles" if x["voix"] == nb else f"Retenu par {x['voix']} modèle{'s' if x['voix'] > 1 else ''} sur {nb}",
              pour=pour, contre=cont)

    if bases:
        solide = all(bases.values())
        t = ("Deux bases solides" if len(bases) > 1 else "Une base solide") if solide else "Une base possible, plus fragile"
        tx = f"Ce genre de cheval finit dans les 5 premiers {'3 fois sur 4' if solide else '6 fois sur 10'}."
        qui = [X[n] for n in bases if n not in np]
        if qui:
            scene("base", [f"{t} : {le([x['n'] for x in qui])}.", tx], titre=t, chevaux=[[x["n"], nom_propre(x["nom"]), x["p"]] for x in qui],
                  texte=tx, note="Une base est un cheval gardé dans toutes les combinaisons.")

    # demande du Dr (30/12/2026) : signes de préparation, surprises, tocards ; rien n'est inventé quand il n'y en a pas
    qui = lambda n: f"Le {n}, {nom_propre(X[n]['nom'])}"  # noqa: E731
    fautes = lambda n: " Risque de faute élevé." if faute(X[n]) else ""  # noqa: E731
    ou = lambda n: "" if n in pris else " Hors de nos 8."  # noqa: E731
    vides = []
    if signes:
        el = [[n, nom_propre(X[n]["nom"]), [["m" if s else "p", "Plutôt favorable" if s else "À se méfier"]], t[0].upper() + t[1:] + "."] for n, s, t in signes]
        scene("reperes", [("Signes de préparation. " if i == 0 else "") + f"{qui(n)} : {'plutôt favorable' if s else 'à se méfier'}. {t[0].upper() + t[1:]}."
                          for i, (n, s, t) in enumerate(signes)], titre="Signes de préparation", chevaux=el,
              note="L'effet est petit : un cheval « à se méfier » peut très bien arriver.")
    elif A.get("signes") is not None:
        vides.append("signe de préparation")
    if surprises or prudence:
        el, li = [], []
        for n in surprises:
            t = next((t for t in X[n]["pour"] if t.startswith("Peu joué par le public")), "Peu joué par le public, mais bien placé par nos calculs.")
            el.append([n, nom_propre(X[n]["nom"]), [["su", "Surprise"]], t + ou(n)])
            li.append(f"{'Surprise possible' if not li else 'Autre surprise possible'} : {qui(n)[0].lower() + qui(n)[1:]}. {t}{fautes(n)}{ou(n)}")
        for n, t in prudence:
            el.append([n, nom_propre(X[n]["nom"]), [["pd", "Prudence"]], t[0].upper() + t[1:] + "."])
            li.append(f"Prudence avec {qui(n)[0].lower() + qui(n)[1:]} : très joué par le public, moins bien placé par nos calculs.")
        scene("reperes", li, titre="Surprises et prudence" if surprises and prudence else "Prudence" if prudence else "Les surprises" if len(surprises) > 1 else "La surprise", chevaux=el, note="")
    if not surprises:
        vides.append("surprise")
    if tocards or profils:
        el, li, par = [], [], p.get("tocard") or {}
        for n in tocards:
            k = par.get("par") if par.get("n") == n else None
            t = "Peu joué par le public, mais gardé par " + (f"{k} de nos modèles qui ignorent la cote." if k and k > 1 else "un de nos modèles qui ignorent la cote."
                                                           if k else "au moins un de nos modèles qui ignorent la cote.")
            el.append([n, nom_propre(X[n]["nom"]), [["tk", "Tocard"]], t])
            li.append(f"{'Tocard à surveiller' if not li else 'Autre tocard'} : {qui(n)[0].lower() + qui(n)[1:]}. " + (t if not li else "") + fautes(n))
        for n in profils:
            el.append([n, nom_propre(X[n]["nom"]), [["pf", "2 profils"]], "Mis devant par nos deux profils, plus loin par les autres modèles."])
            li.append(f"{qui(n)} : mis devant par nos deux modèles de profil, plus loin par les autres.{fautes(n)}")
        note = ""
        if par.get("n") in tocards and re.match(r"plat|trot attelé", c["disc"]):
            note = f"Un tocard comme {'le ' + str(par['n']) if len(tocards) > 1 else 'celui-ci'} finit dans les 5 premiers {'un peu moins de' if p.get('vrai') else 'environ'} 3 fois sur 10."
        elif tocards:
            note = "Un tocard arrive rarement. Nous n'avons pas encore de chiffre pour ce genre de course."
        scene("reperes", li + ([note] if note else []), titre="Les tocards" if len(tocards) > 1 else "Le tocard" if tocards else "Vu par nos profils", chevaux=el, note=note)
    if not tocards and j >= "2026-12-28":                   # les tocards n'étaient pas calculés avant
        vides.append("tocard")
    if vides:
        t = "Pas de " + (", de ".join(vides[:-1]) + " ni de " if vides[1:] else "") + vides[-1] + " signalé" + ("s" if len(vides) > 1 else "e" if vides == ["surprise"] else "") + " aujourd'hui."
        if S[-1]["genre"] == "reperes":
            S[-1]["lignes"].append(dire(t))
            S[-1]["vide"] = t
        else:
            scene("reperes", [t], titre="À surveiller", chevaux=[], note="", vide=t)

    case = lambda n: [n, nom_propre(X[n]["nom"]), f"{X[n]['voix']} sur {nb}", marques(n), [s for m, s, _ in signes if m == n]]  # noqa: E731
    hors = [n for n in dict.fromkeys(tocards + surprises + profils) if n not in pris and n not in remp]
    danger = [n for n in huit if faute(X[n])]
    li = [f"En résumé. En haut : {', '.join('le ' + str(n) for n in huit[:4])}. En bas : {', '.join('le ' + str(n) for n in huit[4:])}."]
    if danger:
        li[0] += f" Attention au risque de faute pour {le(danger)}."
    if remp:
        li.append("En cas de non-partant : " + ", puis ".join(f"le {n}" for n in remp) + ".")
    scene("tableau", li + ["À vous de choisir."], titre="En résumé", haut=[case(n) for n in huit[:4]], bas=[case(n) for n in huit[4:]],
          remp=[case(n) for n in remp], hors=[case(n) for n in hors[:4]], reste=[f"{n} {nom_propre(X[n]['nom'])}" for n in hors[4:]])
    scene("fin", ["Toutes les listes de nos modèles sont sur le site, gratuit et sans abonnement.",
                  "Aucun gain n'est promis. Jouer comporte des risques, et c'est interdit aux mineurs."])
    meta = {"date": j, "id": c["id"], "lieu": lieu, "heure": h, "depart": c["depart"], "quand": quand, "nb": nb, "k": len(tetes),
            "publie": c["prono"]["publie"][11:16].replace(":", " h "), "resume": [x["n"] for x in tetes]}
    return {"meta": meta, "scenes": S}
