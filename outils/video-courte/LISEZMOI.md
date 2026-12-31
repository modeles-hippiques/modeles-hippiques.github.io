# Vidéo courte du Quinté+ pour YouTube
- `court.py` : moins d'une minute, à partir du scénario et de l'aspect de `outils/video-quinte` (lus, jamais modifiés). `youtube.py` : l'envoi.
- Lancée par `.github/workflows/video-courte.yml` (branche « pronostics », même copie sur main) dès que les conseils du Quinté+ sont publiés. Rien ne part à moins de 3 minutes du départ, ni deux fois le même jour (`envois.txt`, et titre déjà présent sur la chaîne).
- Accès : secret GitHub `YOUTUBE_ACCES`, créé par le programme d'autorisation du PC (dossier youtube). Sans lui, rien ne se passe.
- Essai en privé : message de commit contenant [essai-youtube] sur « pronostics ».
- Arrêter : désactiver « Vidéo courte YouTube » dans l'onglet Actions, ou retirer l'accès sur https://myaccount.google.com/connections.
