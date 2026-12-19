# Politique de gouvernance des renseignements personnels — DevisMTL

> Modèle de travail. Recherche juridique, pas un avis juridique; à faire réviser par un membre du Barreau du Québec.
> Exigée par l'art. 3.2 de la *Loi sur la protection des renseignements personnels dans le secteur privé* (RLRQ, c. P-39.1). Des informations détaillées sur cette politique doivent être publiées sur notre site, en termes simples et clairs.

**Adoptée le :** [DATE] par [NOM], exploitant de [NOM DE L'ENTREPRISE] ([NEQ]) · **Révision :** chaque année, ou après tout incident ou changement important.

## 1. Rôles et responsabilités

- **Responsable de la protection des renseignements personnels (art. 3.1) :** [NOM], exploitant et personne ayant la plus haute autorité de l'entreprise. Coordonnées publiées sur le site : [COURRIEL DU RESPONSABLE].
- DevisMTL est exploité par une seule personne. Toute personne qui obtiendra plus tard un accès (employé, pigiste, sous-traitant) devra signer un engagement de confidentialité et recevoir une courte formation avant d'avoir accès à des renseignements personnels.
- Accès administrateur de production : seulement le responsable. Authentification forte (2FA) sur Render, GitHub, Stripe, Resend et Twilio.

## 2. Cycle de vie des renseignements

| Étape | Règle |
| --- | --- |
| Collecte | Seulement ce qui est nécessaire à l'estimation (art. 4, 5). Pas de renseignements sensibles. Avis et consentement au moment de la collecte (art. 8, 14). |
| Utilisation | Seulement pour les fins annoncées (art. 12). Aucune utilisation secondaire sans nouveau consentement. |
| Communication | Seulement à l'entrepreneur concerné et aux sous-traitants liés par contrat (art. 18.3). Hors Québec : EFVP préalable (art. 17). |
| Conservation | Selon le calendrier de la politique de confidentialité (section 7). |
| Destruction | Suppression sécuritaire ou anonymisation à la fin de la durée prévue (art. 23). Les photos sont supprimées avec la demande. |

## 3. Évaluations des facteurs relatifs à la vie privée (EFVP)

Une EFVP est réalisée et documentée avant : tout projet de système d'information touchant des renseignements personnels (art. 3.3), tout nouveau sous-traitant ou changement de pays d'hébergement (art. 17). La première EFVP porte sur l'hébergement Render (Ohio, États-Unis) et les envois par Resend et Twilio. Modèle conseillé : le guide d'EFVP de la CAI.

## 4. Incidents de confidentialité

1. Constater, contenir et documenter l'incident dès sa découverte.
2. Évaluer le risque de préjudice sérieux (sensibilité, conséquences, probabilité d'utilisation malveillante) (art. 3.7).
3. Si DevisMTL agit comme mandataire : aviser l'entrepreneur concerné dans les [48] heures (Entente de mandataire, 3 d)).
4. Si DevisMTL est l'entreprise responsable et que le risque est sérieux : aviser la CAI et les personnes concernées avec diligence (art. 3.5; *Règlement sur les incidents de confidentialité*).
5. Inscrire **tout** incident au registre, même sans risque sérieux (art. 3.8), et le conserver au moins 5 ans.

## 5. Demandes des personnes et plaintes

Les demandes d'accès, de rectification, de portabilité, de retrait du consentement et les plaintes sont reçues à [COURRIEL DU RESPONSABLE]. Accusé de réception sous [5] jours ouvrables, réponse écrite au plus tard **30 jours** après la réception (art. 32). Si la demande vise des renseignements d'un entrepreneur, elle lui est transmise sous [5] jours ouvrables. Chaque demande et plainte est consignée (date, nature, réponse, date de réponse).

## 6. Sécurité

HTTPS partout; mots de passe hachés; empreinte HMAC des adresses IP; aucune donnée personnelle dans les journaux applicatifs; secrets dans les variables d'environnement, jamais dans le code; analyse des secrets (betterleaks) avant chaque publication; mises à jour de sécurité mensuelles; sauvegardes chiffrées et testées.

## 7. Formation et revue

Le responsable relit cette politique et la politique de confidentialité chaque année et après chaque incident, et suit au moins une formation ou lecture de la CAI par année.

---

# Personal Information Governance Policy — English summary

> The French version prevails. Legal research, not legal advice.

Required by s. 3.2 of the Quebec private-sector privacy Act; detailed information about it must be published on the website in clear, simple terms.
- **Roles:** the owner is the privacy officer (s. 3.1); anyone given future access signs a confidentiality undertaking first; production admin access is limited to the owner, with 2FA on all providers.
- **Life cycle:** collect only what is needed (ss. 4–5) with notice and consent (ss. 8, 14); use only for stated purposes (s. 12); share only with the contractor concerned and contracted sub-processors (s. 18.3); PIA before any transfer outside Quebec (s. 17); retain per the privacy-policy schedule; destroy or anonymize at the end (s. 23).
- **PIAs:** before any information-system project involving personal information (s. 3.3) and any new sub-processor or hosting country. The first PIA covers Render (Ohio), Resend and Twilio.
- **Incidents:** contain, assess serious-injury risk (s. 3.7), notify the contractor within [48] hours when acting as service provider, notify the CAI and the people concerned when risk is serious (s. 3.5), record every incident in the register and keep it at least 5 years (s. 3.8).
- **Requests and complaints:** [PRIVACY OFFICER EMAIL]; acknowledge within [5] business days, answer within 30 days (s. 32); log each one.
- **Security and review:** HTTPS, hashed passwords and IPs, no PII in logs, secret scanning, monthly patching, tested encrypted backups; yearly review and after every incident.
