"""Pages /resume/ (la plus récente) et /resume/AAAA-MM-JJ/ ; 30 jours gardés.  Usage : python page.py <site> [jour]
Sans jour : page d'attente, avant le premier résumé."""
import json
import re
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

SITE = Path(sys.argv[1])
R, URL = SITE / "resume", "https://modeles-hippiques.github.io/resume/"
JOURS = "lundi mardi mercredi jeudi vendredi samedi dimanche".split()
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def dit(j):
    d = date.fromisoformat(j)
    return f"{JOURS[d.weekday()]} {'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]}"


def page(titre, sous, corps, racine, image="", adresse=URL):
    og = f'<meta property="og:image" content="{image}"><meta property="og:image:width" content="1080"><meta property="og:image:height" content="1350">' if image else ""
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>{titre}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{sous}">
<meta property="og:type" content="website"><meta property="og:url" content="{adresse}"><meta property="og:locale" content="fr_FR"><meta property="og:title" content="{titre}"><meta property="og:description" content="{sous}">{og}
<link rel="icon" href="{racine}images/photo-profil.png"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..100,500..800&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0c1712);--ink:light-dark(#14211b,#e9f1ec);--doux:light-dark(#53645b,#a3b5ab);--lien:light-dark(#0f5f42,#7fdcae)}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Archivo,"Helvetica Neue",Arial,sans-serif}}
.b{{padding:clamp(20px,4vw,40px) max(5vw,16px)}}.in{{max-width:900px;margin:0 auto}}h1,h2{{line-height:1.12;margin:0;font-weight:800;font-stretch:88%;text-wrap:balance}}h1{{font-size:clamp(27px,4.6vw,42px)}}h2{{font-size:23px;margin:30px 0 12px}}
p{{margin:8px 0;max-width:62ch}}a{{color:var(--lien)}}.d{{color:var(--doux);font-size:15px}}li{{margin:6px 0}}
.tete{{background:#0f4a35;color:#fff}}.tete p{{color:#d8eade}}.ret{{position:sticky;top:0;z-index:20;display:flex;gap:8px;padding:6px max(5vw,12px);background:#0b3627}}
.ret a,.bt{{display:inline-flex;align-items:center;min-height:44px;padding:0 13px;border-radius:6px;color:#fff;font-size:15px;line-height:1.15;font-weight:700;text-decoration:none;border:1px solid #7fa896}}.ret a:first-child,.bt{{background:#d96a00;border-color:#d96a00;color:#1d0f00}}
:focus-visible{{outline:3px solid #d96a00;outline-offset:2px}}.im{{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr))}}.im img{{display:block;width:100%;height:auto;border-radius:12px}}
footer{{background:#0f4a35;color:#e4f1e9;font-size:14px}}@media(max-width:440px){{.ret{{gap:6px;padding-inline:8px}}.ret a{{padding:0 9px;font-size:13.5px}}}}
</style></head><body><nav class="ret" aria-label="Retour"><a href="{racine}">← Accueil du site</a><a href="{racine}pronostics/">Pronostics</a><a href="{racine}conseil/">Conseils</a></nav>
<header class="b tete"><div class="in"><h1>{titre}</h1><p id="et">{sous}</p></div></header><main class="b"><div class="in">{corps}</div></main>
<footer class="b"><div class="in"><p>Projet de recherche indépendant, sans lien avec le PMU, France Galop ou LeTROT. Aucun gain n'est promis.</p><p>Les jeux d'argent sont interdits aux mineurs et comportent des risques : endettement, isolement, dépendance. En France, Joueurs Info Service répond au 09 74 75 13 13 (appel non surtaxé).</p></div></footer>
"""


def ecrire(dossier, texte):
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "index.html").write_text(texte + "</body></html>\n", encoding="utf-8")


def corps(j, i, racine, vers, autres):
    im = lambda a, b, t: '<div class="im">' + "".join(f'<img src="{vers}{k}.png" width="1080" height="1350" loading="lazy" alt="{t}, page {k - a + 1}">' for k in range(a, b)) + "</div>"  # noqa: E731
    a, b = 1 + i["bilan"], 1 + i["bilan"] + i["programme"]
    t = f'<p><a class="bt" href="{vers}resume.pdf">Télécharger le résumé (PDF)</a></p>'
    if i["bilan"]:
        t += f'<h2>Le bilan de la veille, {dit(i["veille"])}</h2>' + im(1, a, "Bilan de la veille")
    if i["programme"]:
        t += (f'<h2>Le programme du jour</h2><p>Listes provisoires du matin : elles peuvent changer. Les listes définitives sortent environ une heure avant chaque départ, sur la '
              f'<a href="{racine}pronostics/">page Pronostics</a>.</p>') + im(a, b, "Programme provisoire du jour")
    if i["detail"]:
        t += "<h2>La veille, course par course</h2>" + im(b, b + i["detail"], "La veille en détail")
    if autres:
        t += "<h2>Les résumés précédents</h2><ul>" + "".join(f'<li><a href="{racine}resume/{x}/">{dit(x)}</a></li>' for x in autres[:10]) + "</ul>"
    return t


if len(sys.argv) < 3:
    ecrire(R, page("Le résumé du matin", "Chaque matin vers 11 h : le bilan de la veille et le programme du jour. Gratuit, sans abonnement.",
                   '<p>Le premier résumé arrive le jeudi 31 décembre, vers 11 h.</p><p><a href="../pronostics/">Voir les pronostics du jour</a>, publiés environ une heure avant chaque course.</p>', "../"))
    sys.exit()
j = sys.argv[2]
limite = f"{date.fromisoformat(j) - timedelta(days=30)}"
tous = sorted((d.name for d in R.iterdir() if re.fullmatch(r"\d{4}-\d\d-\d\d", d.name) and (d / "info.json").exists()), reverse=True)
for x in [x for x in tous if x < limite]:
    shutil.rmtree(R / x)
autres = [x for x in tous if limite <= x < j]
i = json.loads((R / j / "info.json").read_text())
titre, sous, image = f"Le résumé du {dit(j)}", "Le bilan de la veille et le programme du jour, toutes les courses. Gratuit, sans abonnement. Aucun gain promis.", f"{URL}{j}/1.png"
ecrire(R / j, page(titre, sous, corps(j, i, "../../", "", autres), "../../", image, f"{URL}{j}/"))
ecrire(R, page(titre, sous, corps(j, i, "../", f"{j}/", autres), "../", image, f"{URL}{j}/")
       + f"<script>if(new Intl.DateTimeFormat('en-CA',{{timeZone:'Europe/Paris'}}).format(new Date())>'{j}')document.getElementById('et').textContent=\"C'est le dernier résumé publié. Celui d'aujourd'hui arrive vers 11 h.\"</script>")
