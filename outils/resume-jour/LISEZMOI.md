# Bilan du soir, toutes les courses (demandes du Dr, 30/12/2026)
- RÈGLE DU DR : le bilan seulement. Jamais de programme ni de liste d'avant-course ici : les pronostics se lisent sur le site, une heure avant chaque course.
- Chaque soir après la dernière arrivée, `.github/workflows/resume-jour.yml` (branches « pronostics » et main) fabrique tout, sans le PC : pret.py choisit le jour, resume.cjs dessine, page.py écrit /resume/. Contrôle de secours à 22 h 45 UTC, puis le lendemain matin.
- Résultat : `resume/AAAA-MM-JJ/`, la date est celle DES COURSES : 1.png (bilan), 2.png… (course par course), resume.pdf ; paysage-1.png… (1366 x 599, pour Facebook ; contenu dans les 1140 points du centre, car Facebook recadre les côtés) ; info.json : nombre de pages « bilan », « detail » et « paysage ».
- Liste comparée à l'arrivée, partout (plat, trot, obstacle, petites courses) : la SYNTHÈSE de nos modèles, faite avec les listes figées avant le départ. 11 partants et plus : ses 6 ou 8 premiers chevaux face aux 5 premiers ; 10 et moins : ses 3 ou 4 bases face aux 3 premiers. Le public à nombre de chevaux égal (6, ou les bases).
- L'ordre des chevaux est lu dans pronostics/index.html (ordreSyn, six, huit) : si ces fonctions changent de nom, resume.cjs s'arrête avec un message clair.
- Essai sans publier : message de commit contenant [essai-resume] sur « pronostics » (bilan du 28/12).
