# Vidéo quotidienne du Quinté+
- Lancée par GitHub (`.github/workflows/video-quinte.yml`, sur la branche « pronostics ») dès que le PC publie les conseils du Quinté+, environ une heure avant le départ. Rien ne part après le départ.
- `textes.py` : le scénario (phrases des conseils publiés, jamais un « pour » sans « contre »). `scene.html` : l'aspect. `film.cjs` : les images. `fabriquer.py` : voix, montage, page.
- Résultat : `video/AAAA-MM-JJ/` et `video/index.html` (la plus récente). Les vidéos de plus de 30 jours sont retirées.
- Essai : `python fabriquer.py <branche pronostics> <dossier de sortie> <dossier kokoro-multi-lang-v1_0> --jour 2026-12-26 --course R1C9 --essai`
- Arrêter : désactiver « Vidéo du Quinté » dans l'onglet Actions du dépôt.
