# Résumé quotidien du matin (demande du Dr, 30/12/2026)
- Une fois par jour, vers 11 h : bilan de la veille, programme provisoire du jour (sans le Quinté+), puis la veille course par course.
- Le PC envoie `AAAA-MM-JJ/matin.json` sur la branche « pronostics » (resume_matin.py) ; `.github/workflows/resume-jour.yml` (sur cette branche et sur main) fabrique tout. Rien après 15 h.
- Résultat : `resume/AAAA-MM-JJ/` (1.png, 2.png…, resume.pdf, info.json : nombre de pages « bilan », « programme », « detail », dans cet ordre). Pour Facebook : les pages « bilan » et « programme » seulement.
- Règles de compte : 11 partants et plus, nos 6 ou 8 chevaux face aux 5 premiers ; 10 et moins, nos 3 ou 4 bases face aux 3 premiers ; le public à nombre de chevaux égal (6, ou les bases).
- L'ordre des chevaux est lu dans pronostics/index.html (ordreSyn, six, huit) : si ces fonctions changent de nom, resume.cjs s'arrête avec un message clair.
- Essai sans publier : message de commit contenant [essai-resume] sur « pronostics » (bilan du 28/12).

Images larges (30/12/2026) : paysage-1.png, paysage-2.png… (1366 x 599), bilan puis programme, dans l'ordre de publication ; leur nombre est le champ « paysage » de info.json. Pour Facebook seulement, pas montrées sur la page.
