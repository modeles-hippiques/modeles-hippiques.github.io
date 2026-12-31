"""Envoie la vidéo courte sur la chaîne YouTube du projet, avec la bibliothèque standard seulement.

python youtube.py <dossier de court.py : short.mp4, texte.txt> --depart 2026-12-31T15:15+01:00 [--prive]

Accès : variable YOUTUBE_ACCES (secret GitHub), JSON {client_id, client_secret, refresh_token}. Jamais affichée.
Garde-fous : seulement la chaîne attendue, jamais deux fois le même titre, jamais à moins de 3 minutes du départ (sauf essai privé).
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

CHAINE = "La force des modèles hippiques"
API = "https://www.googleapis.com/youtube/v3/"
ENVOI = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"


def appel(url, donnees=None, entetes=None, methode=None):
    r = urllib.request.Request(url, data=donnees, headers=entetes or {}, method=methode)
    try:
        with urllib.request.urlopen(r, timeout=300) as f:
            return f.headers, f.read()
    except urllib.error.HTTPError as e:
        # le corps d'une erreur Google dit la raison et ne contient pas la clé
        raise SystemExit(f"Refus de Google ({e.code}) : {e.read().decode('utf-8', 'replace')[:600]}") from None


def jeton(acces):
    corps = urllib.parse.urlencode({**{k: acces[k] for k in ("client_id", "client_secret", "refresh_token")}, "grant_type": "refresh_token"}).encode()
    return json.loads(appel("https://oauth2.googleapis.com/token", corps)[1])["access_token"]


def lire_texte(f):
    t = Path(f).read_text(encoding="utf-8")
    titre, reste = t.split("TITRE\n", 1)[1].split("\n\nDESCRIPTION\n", 1)
    if not titre or len(titre) > 100 or "<" in t or ">" in t:
        raise SystemExit("Titre ou description refusés par YouTube.")
    return titre, reste.strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dossier", type=Path), p.add_argument("--depart", required=True), p.add_argument("--prive", action="store_true")
    a = p.parse_args()
    trop_tard = lambda: datetime.now(ZoneInfo("Europe/Paris")) >= datetime.fromisoformat(a.depart) - timedelta(minutes=3)  # noqa: E731
    titre, description = lire_texte(a.dossier / "texte.txt")
    if a.prive:
        titre = "[Essai privé] " + titre[:80]
    elif trop_tard():
        raise SystemExit("Départ trop proche : rien n'est envoyé.")
    H = {"Authorization": "Bearer " + jeton(json.loads(os.environ["YOUTUBE_ACCES"]))}
    c = json.loads(appel(API + "channels?part=snippet,contentDetails&mine=true", entetes=H)[1]).get("items") or []
    if len(c) != 1 or c[0]["snippet"]["title"].strip() != CHAINE:
        raise SystemExit("L'autorisation ne porte pas sur la chaîne du projet : rien n'est envoyé.")
    liste = c[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    try:
        q = urllib.request.Request(API + f"playlistItems?part=snippet&maxResults=20&playlistId={liste}", headers=H)
        deja = json.loads(urllib.request.urlopen(q, timeout=60).read()).get("items", [])
    except urllib.error.HTTPError as e:
        if e.code != 404:       # 404 : chaîne encore sans vidéo
            raise
        deja = []
    if any(x["snippet"]["title"] == titre for x in deja):
        return print("Déjà sur la chaîne.")
    video = (a.dossier / "short.mp4").read_bytes()
    fiche = {"snippet": {"title": titre, "description": description, "categoryId": "17", "defaultLanguage": "fr", "defaultAudioLanguage": "fr"},
             "status": {"privacyStatus": "private" if a.prive else "public", "selfDeclaredMadeForKids": False}}
    if not a.prive and trop_tard():
        raise SystemExit("Départ trop proche : rien n'est envoyé.")
    h, _ = appel(ENVOI, json.dumps(fiche).encode(), {**H, "Content-Type": "application/json; charset=UTF-8",
                                                     "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(video))})
    v = json.loads(appel(h["Location"], video, {**H, "Content-Type": "video/mp4"}, "PUT")[1])
    print(f"Envoyée : https://www.youtube.com/shorts/{v['id']} ({v['status']['privacyStatus']})")


if __name__ == "__main__":
    sys.exit(main())
