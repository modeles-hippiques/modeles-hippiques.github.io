# Vidéo quotidienne du Quinté+
- Lancée par GitHub (`.github/workflows/video-quinte.yml`, sur la branche « pronostics ») dès que le PC publie les conseils du Quinté+, environ une heure avant le départ. Rien ne part après le départ.
- `textes.py` : le scénario (phrases des conseils publiés, jamais un « pour » sans « contre »). `scene.html` : l'aspect. `film.cjs` : les images. `fabriquer.py` : voix, montage, page.
- Depuis le 30/12/2026 : surprises, signes de préparation, tocards, 8 chevaux (4 + 4) et remplaçants « En cas de non-partant ». Tout vient du `listes.json` de `outils/images-quinte/images_quinte.cjs`, comme l'image du Quinté+ : les deux ne peuvent pas se contredire.
- Depuis le 31/12/2026 : la première image, sans fondu, montre déjà l'hippodrome, l'heure et nos 8 numéros (couverture du Reel) ; la voix cite les 4 premiers en premier.
- Secours : `fabriquer.py` essaie dans l'ordre `textes.py` + `scene.html`, puis la version du 30/12/2026 (`textes_3012.py`, `scene_3012.html`), puis celle du 28/12/2026 (`textes_secours.py`, `scene_secours.html`). Chaque échec laisse un avertissement dans l'onglet Actions. `--secours` prend d'office la plus ancienne.
- Résultat : `video/AAAA-MM-JJ/` et `video/index.html` (la plus récente). Les vidéos de plus de 30 jours sont retirées.
- Essai : `python fabriquer.py <branche pronostics> <dossier de sortie> <dossier kokoro-multi-lang-v1_0> --jour 2026-12-26 --course R1C9 --essai`
- Arrêter : désactiver « Vidéo du Quinté » dans l'onglet Actions du dépôt.
