"""Vidéo du Quinté+ du jour : python fabriquer.py <branche pronostics> <racine du site> <dossier de la voix> [--jour J] [--course RxCy --essai]

Sans --essai : ne fait rien (code 0) s'il n'y a pas encore de conseil pour le Quinté, si la vidéo existe ou si la course est partie.
Écrit video/AAAA-MM-JJ/{quinte.mp4,affiche.jpg,partage.jpg,index.html}, video/index.html et video/liste.json.
"""
import argparse
import html
import importlib
import json
import os
import re
import shutil
import subprocess as sp
import sys
import tempfile
import traceback
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


ICI, SR, IPS, GARDE = Path(__file__).resolve().parent, 24000, 25, 30
URL = "https://modeles-hippiques.github.io/"


def lire(f):
    return json.loads(Path(f).read_text(encoding="utf-8"))


def voix(scenes, modele, sortie):
    """Lit chaque phrase, cale les scènes sur la voix, écrit la bande son. Renvoie la durée."""
    import numpy as np
    import sherpa_onnx as so
    import soundfile as sf
    d = str(modele) + "/"
    tts = so.OfflineTts(so.OfflineTtsConfig(max_num_sentences=1, model=so.OfflineTtsModelConfig(num_threads=4, kokoro=so.OfflineTtsKokoroModelConfig(
        model=d + "model.onnx", voices=d + "voices.bin", tokens=d + "tokens.txt", data_dir=d + "espeak-ng-data", dict_dir=d + "dict", lexicon="", lang="fr"))))
    morceaux = []
    for s in scenes:
        t, s["debuts"], pistes = .35, [], []
        for x in s["lignes"]:
            a = tts.generate(x, sid=30, speed=1.05)
            y = np.array(a.samples, "float32")
            if a.sample_rate != SR or len(y) < SR * .3:
                raise RuntimeError(f"voix absente : {x}")
            s["debuts"].append(round(t, 3))
            pistes.append((t, y))
            t += len(y) / SR + .28
        s["duree"] = round((t + (1.6 if s["genre"] in ("fin", "resume") else .25)) * IPS) / IPS
        piste = np.zeros(round(s["duree"] * SR), "float32")
        for t0, y in pistes:
            i = int(t0 * SR)
            piste[i:i + len(y)] += y[:len(piste) - i]
        morceaux.append(piste)
    son = np.concatenate(morceaux)
    sf.write(sortie, son, SR)
    return len(son) / SR


def monter(P, tmp, sortie):
    tout, k = tmp / "tout", 0
    tout.mkdir()
    for i, s in enumerate(P["scenes"]):
        images = sorted((tmp / "images" / f"{i:02d}").glob("*.jpg"))
        if len(images) != round(s["duree"] * IPS):
            raise RuntimeError(f"scène {i} : {len(images)} images")
        for f in images:
            (tout / f"{k:06d}.jpg").hardlink_to(f)
            k += 1
    sp.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(IPS), "-i", str(tout / "%06d.jpg"), "-i", str(tmp / "voix.wav"),
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:v", "libx264", "-preset", "fast", "-crf", "24", "-g", "250", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "80k",
            "-movflags", "+faststart", str(sortie)], check=True)


def page(m, jours, racine):
    """Page d'un jour ; racine = chemin relatif vers l'accueil du site."""
    e, j = html.escape, m["date"]
    v, q = f"{racine}video/{j}/", m["quand"]
    autres = "".join(f'<li><a href="{racine}video/{x["date"]}/">{e(x["quand"])}, {e(x["lieu"])}</a></li>' for x in jours if x["date"] != j)
    titre = f"Quinté+ du {q}, {m['lieu']} : le pour et le contre en vidéo"
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>{e(titre)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Le pour et le contre de nos {m['k']} premiers chevaux, en {m['minutes']}. Gratuit, sans abonnement. Aucun gain promis.">
<meta property="og:type" content="website"><meta property="og:url" content="{URL}video/{j}/"><meta property="og:locale" content="fr_FR"><meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="En {m['minutes']}, avant la course. Gratuit, sans abonnement. Aucun gain promis."><meta property="og:image" content="{URL}video/{j}/partage.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<link rel="icon" href="{racine}images/photo-profil.png"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..100,500..800&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0c1712);--ink:light-dark(#14211b,#e9f1ec);--doux:light-dark(#53645b,#a3b5ab);--lien:light-dark(#0f5f42,#7fdcae)}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Archivo,"Helvetica Neue",Arial,sans-serif}}
.b{{padding:clamp(20px,4vw,40px) max(5vw,16px)}}.in{{max-width:900px;margin:0 auto}}h1,h2{{line-height:1.12;margin:0;font-weight:800;font-stretch:88%;text-wrap:balance}}h1{{font-size:clamp(27px,4.6vw,42px)}}h2{{font-size:21px;margin-top:22px}}
p{{margin:8px 0;max-width:62ch}}a{{color:var(--lien)}}.d{{color:var(--doux);font-size:15px}}li{{margin:6px 0}}
.tete{{background:#0f4a35;color:#fff}}.tete p{{color:#d8eade}}.ret{{position:sticky;top:0;z-index:20;display:flex;gap:8px;padding:6px max(5vw,12px);background:#0b3627}}
.ret a{{display:flex;align-items:center;min-height:44px;padding:0 13px;border-radius:6px;color:#fff;font-size:15px;line-height:1.15;font-weight:700;text-decoration:none;border:1px solid #7fa896}}.ret a:first-child{{background:#d96a00;border-color:#d96a00;color:#1d0f00}}
:focus-visible{{outline:3px solid #d96a00;outline-offset:2px}}.co{{display:grid;gap:24px 44px;grid-template-columns:minmax(0,360px) minmax(0,1fr);align-items:start}}
video{{display:block;width:100%;aspect-ratio:9/16;max-height:84vh;border-radius:12px;background:#0f4a35}}footer{{background:#0f4a35;color:#e4f1e9;font-size:14px}}
@media(max-width:700px){{.co{{grid-template-columns:minmax(0,1fr)}}video{{max-width:360px;margin:0 auto}}}}@media(max-width:440px){{.ret{{gap:6px;padding-inline:8px}}.ret a{{padding:0 9px;font-size:13.5px}}}}
</style></head><body><nav class="ret" aria-label="Retour"><a href="{racine}">← Accueil du site</a><a href="{racine}pronostics/">Pronostics</a><a href="{racine}conseil/">Conseils</a></nav>
<header class="b tete"><div class="in"><h1>Quinté+ du {e(q)}, {e(m['lieu'])}</h1><p id="et">Le pour et le contre de nos {m['k']} premiers chevaux, en {m['minutes']}. Départ à {m['heure']}.</p></div></header>
<main class="b"><div class="in co"><div><video controls playsinline preload="none" poster="{v}affiche.jpg" width="1080" height="1920" aria-label="Vidéo : Quinté+ du {e(q)}, le pour et le contre"><source src="{v}quinte.mp4" type="video/mp4">Votre navigateur ne lit pas la vidéo. <a href="{v}quinte.mp4">Télécharger la vidéo</a></video><p class="d">Environ {m['mo']} Mo.</p></div>
<div><h2 style="margin-top:0">Pour aller plus loin</h2><p><a href="{racine}conseil/#{j}/{m['id']}">Lire tous les points pour et contre</a>, cheval par cheval.</p><p><a href="{racine}pronostics/#{j}/{m['id']}">Voir les listes de tous nos modèles</a>, et l'arrivée après la course.</p>
<p class="d">Vidéo faite avec les conseils publiés à {m['publie']}, avant le départ. Elle ne change plus ensuite. La voix est une voix de synthèse : la prononciation de certains noms peut surprendre.</p>
{'<h2>Les vidéos précédentes</h2><ul>' + autres + '</ul>' if autres else ''}</div></div></main>
<footer class="b"><div class="in"><p>Projet de recherche indépendant, sans lien avec le PMU, France Galop ou LeTROT. Aucun gain n'est promis.</p><p>Les jeux d'argent sont interdits aux mineurs et comportent des risques : endettement, isolement, dépendance. En France, Joueurs Info Service répond au 09 74 75 13 13 (appel non surtaxé).</p>
<p>Voix de synthèse : Kokoro (licence Apache 2.0), voix française issue du corpus SIWIS (CC BY 4.0).</p></div></footer>
<script>if(new Intl.DateTimeFormat('en-CA',{{timeZone:'Europe/Paris'}}).format(new Date())>'{j}'&&/\\/video\\/(index\\.html)?$/.test(location.pathname))document.getElementById('et').textContent="C'est la dernière vidéo publiée. Celle d'aujourd'hui arrive un peu moins d'une heure avant le Quinté+."</script></body></html>
"""


# présentations essayées dans l'ordre : celle du 31/12/2026 (chevaux dès la première image), puis celles du 30/12 et du 28/12 en secours
VERSIONS = [("textes", "scene.html"), ("textes_3012", "scene_3012.html"), ("textes_secours", "scene_secours.html")]


def fabriquer(a, c, A, t, version):
    """Fabrique t/quinte.mp4 et t/images ; renvoie (plan, durée)."""
    module, scene = version
    if module == "textes_secours":
        from textes_secours import scenario
        P = scenario(c, A, avertissement=a.avertissement)
    else:
        scenario = importlib.import_module(module).scenario
        # mêmes données que l'image du Quinté+ : on lit ce que son programme écrit
        sp.run(["node", str(ICI.parent / "images-quinte" / "images_quinte.cjs"), str(a.donnees / A["date"] / f"{c['id']}.json"), str(t / "quinte")], check=True, timeout=180)
        P = scenario(c, A, lire(t / "quinte" / "listes.json"), avertissement=a.avertissement)
    duree = voix(P["scenes"], a.voix, t / "voix.wav")
    (t / "plan.json").write_text(json.dumps(P, ensure_ascii=False), encoding="utf-8")
    sp.run(["node", str(ICI / "film.cjs"), str(t / "plan.json"), str(t / "images")], check=True, timeout=900,
           env={**os.environ, "SCENE": scene})
    monter(P, t, t / "quinte.mp4")
    vraie = float(sp.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(t / "quinte.mp4")]))
    if abs(vraie - duree) > .5:
        raise RuntimeError(f"durée {vraie} au lieu de {duree}")
    return P, duree


def main():
    p = argparse.ArgumentParser()
    p.add_argument("donnees", type=Path), p.add_argument("site", type=Path), p.add_argument("voix", type=Path)
    p.add_argument("--jour"), p.add_argument("--course"), p.add_argument("--essai", action="store_true")
    p.add_argument("--avertissement", default="", help="phrase dite et montrée en tête d'un essai")
    p.add_argument("--secours", action="store_true", help="présentation du 28/12/2026")
    p.add_argument("--pret", action="store_true", help="dit seulement s'il y a une vidéo à faire (PRET)")
    a = p.parse_args()
    paris = datetime.now(ZoneInfo("Europe/Paris"))
    j = a.jour or f"{paris:%Y-%m-%d}"
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", j):
        raise SystemExit("jour invalide")
    if not (a.donnees / j / "jour.json").exists():
        return print("Programme du jour pas encore publié.")
    c = next((c for c in lire(a.donnees / j / "jour.json")["courses"] if (c["id"] == a.course if a.course else c.get("quinte"))), None)
    if not c or not c.get("prono") or not re.fullmatch(r"R\d+C\d+", c["id"]) or not (a.donnees / j / "conseil" / f"{c['id']}.json").exists():
        return print("Pas encore de conseil pour le Quinté.")
    parti = lambda: datetime.now(ZoneInfo("Europe/Paris")) >= datetime.fromisoformat(c["depart"])  # noqa: E731
    V = a.site / "video"
    d = V / j
    if not a.essai and (c.get("annulee") or parti()):
        return print("Course partie ou annulée : pas de vidéo après le départ.")
    if not a.essai and (d / "quinte.mp4").exists():
        return print("Vidéo déjà faite.")
    if a.pret:
        return print("PRET")
    A = lire(a.donnees / j / "conseil" / f"{c['id']}.json")
    P = None
    for version in VERSIONS[-1:] if a.secours else VERSIONS:  # si une présentation échoue, la précédente part quand même
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            try:
                P, duree = fabriquer(a, c, A, t, version)
            except Exception:
                if version == VERSIONS[-1]:
                    raise
                traceback.print_exc()
                print(f"::warning::Présentation {version[0]} en échec : vidéo refaite avec la précédente.", flush=True)
                continue
            if not a.essai and parti():
                return print("Course partie pendant la fabrication : vidéo non publiée.")
            d.mkdir(parents=True, exist_ok=True)
            shutil.copy(t / "quinte.mp4", d / "quinte.mp4")
            shutil.copy(sorted((t / f"images/{[s['genre'] for s in P['scenes']].index('titre'):02d}").glob("*.jpg"))[-1], d / "affiche.jpg")
            shutil.copy(t / "images/partage.jpg", d / "partage.jpg")
            if a.essai:
                shutil.copy(t / "plan.json", d / "plan.json")
            break
    m = P["meta"]
    mn, s = divmod(round(duree / 5) * 5, 60)
    m["minutes"] = f"{mn} minute{'s' if mn > 1 else ''}" + (f" {s}" if s else "") if mn else f"{s} secondes"
    m["mo"] = max(1, round((d / "quinte.mp4").stat().st_size / 1e6))
    vieux = f"{datetime.fromisoformat(j) - timedelta(days=GARDE):%Y-%m-%d}"
    jours = [x for x in (lire(V / "liste.json") if (V / "liste.json").exists() else []) if x["date"] != j]
    for x in [x for x in jours if x["date"] < vieux]:
        if re.fullmatch(r"\d{4}-\d\d-\d\d", x["date"]):
            shutil.rmtree(V / x["date"], ignore_errors=True)
    jours = sorted([x for x in jours if x["date"] >= vieux] + [m], key=lambda x: x["date"], reverse=True)
    (V / "liste.json").write_text(json.dumps(jours, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "index.html").write_text(page(m, jours, "../../"), encoding="utf-8")
    (V / "index.html").write_text(page(jours[0], jours, "../"), encoding="utf-8")
    print(f"Vidéo faite : {j} {c['id']}, {duree:.0f} s, {(d / 'quinte.mp4').stat().st_size / 1e6:.1f} Mo")


if __name__ == "__main__":
    sys.exit(main())
