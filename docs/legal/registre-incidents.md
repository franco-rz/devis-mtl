# Registre des incidents de confidentialité — DevisMTL

> Modèle de travail. Recherche juridique, pas un avis juridique; à faire réviser par un membre du Barreau du Québec.
> Exigé par l'art. 3.8 de la *Loi sur la protection des renseignements personnels dans le secteur privé* et le *Règlement sur les incidents de confidentialité* (RLRQ, c. P-39.1, r. 3.1). **Tous** les incidents y sont inscrits, même ceux qui ne présentent pas de risque de préjudice sérieux. Conserver chaque inscription **au moins 5 ans** après la date à laquelle l'entreprise a pris connaissance de l'incident. Remettre une copie à la CAI sur demande.

Un « incident de confidentialité » est tout accès, utilisation ou communication non autorisés par la loi d'un renseignement personnel, ainsi que sa perte ou toute autre atteinte à sa protection (art. 3.6).

Tenir le registre dans [registre-incidents.csv](registre-incidents.csv) (une ligne par incident). Ne pas y copier de renseignements personnels inutiles : décrire les catégories, pas les données elles-mêmes. Ne pas verser le fichier rempli dans le dépôt Git public.

## Champs à remplir

| # | Champ | Explication |
| --- | --- | --- |
| 1 | No d'incident | AAAA-NNN |
| 2 | Rôle de DevisMTL | « Entreprise responsable » ou « Mandataire de [entrepreneur] » |
| 3 | Description des renseignements visés | Catégories (ex. noms et courriels de clients potentiels). Si inconnues, expliquer pourquoi. |
| 4 | Circonstances | Ce qui s'est passé, cause connue ou présumée |
| 5 | Date ou période de l'incident | Si inconnue, période approximative |
| 6 | Date de prise de connaissance | Date à laquelle DevisMTL l'a appris |
| 7 | Nombre de personnes visées | Exact ou approximatif |
| 8 | Évaluation du risque de préjudice sérieux | Sensibilité, conséquences appréhendées, probabilité d'utilisation préjudiciable; conclusion (oui/non) et raisons |
| 9 | Avis à la CAI | Date de transmission, ou « non requis » avec motif |
| 10 | Avis aux personnes | Date et moyen, ou « non requis » avec motif; avis public si applicable |
| 11 | Avis à l'entrepreneur (si mandataire) | Date et heure |
| 12 | Mesures prises | Mesures pour diminuer le risque de préjudice et éviter qu'un incident semblable se reproduise, avec dates |
| 13 | Personne qui inscrit | Nom et date de l'inscription |

Pour aviser la CAI : utiliser le formulaire de déclaration d'incident de confidentialité publié sur https://www.cai.gouv.qc.ca.

---

## Privacy incident register (English)

Required by s. 3.8 of the Quebec private-sector privacy Act and the *Regulation respecting confidentiality incidents* (CQLR c. P-39.1, r. 3.1). Record **every** incident, even with no risk of serious injury; keep entries at least 5 years after learning of the incident; give a copy to the CAI on request. Use `registre-incidents.csv`, one row per incident, with categories rather than the personal data itself, and keep the filled-in file out of the public Git repository. If PIPEDA also applies (for example, data about people outside Quebec), its breach-record rule (keep 24 months, *Breach of Security Safeguards Regulations*, SOR/2018-64, s. 6) is covered by the 5-year retention above.
