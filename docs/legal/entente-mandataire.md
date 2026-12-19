# Annexe A — Entente de mandataire relative aux renseignements personnels

> Modèle de travail. Recherche juridique, pas un avis juridique; à faire réviser par un membre du Barreau du Québec.
> Fondement : *Loi sur la protection des renseignements personnels dans le secteur privé* (RLRQ, c. P-39.1), art. 18.3 (mandataire) et art. 17 (communication à l'extérieur du Québec). Équivalent anglais : *Data Processing Agreement / Service-Provider Addendum*.

**Entre :** [NOM DE L'ENTREPRENEUR], [NEQ DE L'ENTREPRENEUR], [ADRESSE] (« l'**Entrepreneur** », entreprise responsable des renseignements)
**et :** [NOM DE L'ENTREPRISE] exploitant DevisMTL, [NEQ], [ADRESSE POSTALE] (« **DevisMTL** », mandataire)

Cette entente fait partie des Conditions d'abonnement. En cas de conflit, elle prévaut pour tout ce qui touche aux renseignements personnels.

## 1. Objet et instructions

1.1 L'Entrepreneur confie à DevisMTL la tâche de recueillir, conserver, utiliser et communiquer, **pour son compte**, les renseignements personnels de ses clients et clients potentiels (les « **Renseignements** ») **dans le seul but** de fournir le service DevisMTL : calculer et transmettre des estimations, envoyer les suivis configurés par l'Entrepreneur, gérer les désabonnements, afficher les demandes dans le tableau de bord et, si l'Entrepreneur l'active, les transmettre à son webhook.

1.2 DevisMTL n'utilise pas les Renseignements à d'autres fins, ne les vend pas, ne les communique pas à d'autres clients et ne s'en sert pas pour entraîner des modèles ou faire du profilage.

## 2. Renseignements visés

Nom, courriel, téléphone, code postal, détails de la demande, photos facultatives, preuve de consentement (texte affiché, horodatage, empreinte HMAC de l'adresse IP), statut de désabonnement, historique des messages.

## 3. Mesures de protection (art. 18.3)

DevisMTL s'engage à :

a) prendre des mesures de sécurité raisonnables compte tenu de la sensibilité des Renseignements : chiffrement en transit (HTTPS), mots de passe hachés, contrôle d'accès, séparation logique des données de chaque Entrepreneur, journalisation minimale sans renseignements personnels, sauvegardes protégées;
b) limiter l'accès aux personnes qui en ont besoin pour fournir le service et les lier à une obligation de confidentialité;
c) ne pas conserver les Renseignements après la fin de l'entente (section 7);
d) **aviser sans délai le responsable de la protection des renseignements personnels de l'Entrepreneur**, et au plus tard dans les [48] heures suivant sa découverte, de toute violation ou tentative de violation de ces obligations et de tout incident de confidentialité, et lui fournir l'information nécessaire pour qu'il évalue le risque de préjudice sérieux, avise la CAI et les personnes concernées et tienne son registre (art. 3.5 à 3.8);
e) permettre à l'Entrepreneur, sur préavis raisonnable et au plus une fois par année sauf incident, de vérifier le respect de cette entente, notamment par un questionnaire écrit ou la remise de documents;
f) aider l'Entrepreneur à répondre aux demandes d'accès, de rectification, de portabilité ou de retrait présentées par les personnes concernées dans les délais de la loi (art. 27, 28, 32), et lui transmettre dans les [5] jours ouvrables toute demande reçue directement.

## 4. Sous-traitants

4.1 L'Entrepreneur autorise DevisMTL à recourir aux sous-traitants suivants : Render (hébergement, États-Unis), Resend (courriel, États-Unis), Twilio (texto, États-Unis) [et Stripe, pour la facturation de l'Entrepreneur seulement].
4.2 DevisMTL impose à chaque sous-traitant des obligations de protection au moins équivalentes par contrat écrit et demeure responsable de leurs actes.
4.3 DevisMTL avise l'Entrepreneur par courriel au moins [30] jours avant d'ajouter ou de remplacer un sous-traitant. L'Entrepreneur peut s'y opposer et résilier l'abonnement sans pénalité avec remboursement de la partie non utilisée.

## 5. Communication à l'extérieur du Québec (art. 17)

5.1 Les Renseignements sont hébergés et traités aux **États-Unis**.
5.2 Avant de confier les Renseignements à DevisMTL, l'Entrepreneur doit réaliser une évaluation des facteurs relatifs à la vie privée (EFVP). DevisMTL lui fournit, sur demande, un **résumé d'EFVP** décrivant la sensibilité des Renseignements, les finalités, les mesures de protection (y compris contractuelles) et le régime juridique applicable aux États-Unis.
5.3 DevisMTL s'engage à ne pas déplacer l'hébergement vers un autre État sans l'avis prévu à l'article 4.3.

## 6. Obligations de l'Entrepreneur

L'Entrepreneur : désigne son responsable de la protection des renseignements personnels et publie sa politique de confidentialité, en y nommant DevisMTL comme fournisseur et en mentionnant l'hébergement aux États-Unis; fournit les coordonnées exactes (dont une adresse postale) exigées par la LCAP; ne configure pas de questions qui recueillent des renseignements non nécessaires (art. 5) ou sensibles; réalise l'EFVP prévue à l'article 5.2.

## 7. Conservation, restitution et destruction

7.1 Pendant l'abonnement, DevisMTL applique le calendrier de conservation de sa politique de confidentialité, sauf instruction écrite contraire de l'Entrepreneur.
7.2 À la fin de l'abonnement, DevisMTL remet à l'Entrepreneur, sur demande présentée dans les [30] jours, une copie de ses Renseignements dans un format structuré (CSV), puis les détruit de façon sécuritaire, y compris les photos, au plus tard [60] jours après la fin. Les copies de sauvegarde sont détruites selon leur cycle normal, au plus tard [90] jours après la fin.
7.3 DevisMTL confirme la destruction par écrit sur demande.

## 8. Durée

Cette entente s'applique tant que DevisMTL détient des Renseignements de l'Entrepreneur, même après la fin de l'abonnement.

Signatures (ou acceptation électronique lors de l'abonnement) :

[NOM DE L'ENTREPRENEUR] ____________ Date : ______
[NOM DE L'ENTREPRISE] (DevisMTL) ____________ Date : ______

---

## Schedule A — Service-Provider Agreement (English summary)

> The French version prevails. Legal research, not legal advice.

- **Roles:** the Contractor is the business responsible for its customers' personal information; DevisMTL is its service provider (mandataire) under s. 18.3 of the Quebec private-sector privacy Act.
- **Purpose limit:** DevisMTL processes the data only to provide the service (estimates, configured follow-ups, opt-outs, dashboard, optional webhook). No sale, no cross-client sharing, no model training or profiling.
- **Safeguards:** HTTPS, hashed passwords, access control, per-tenant separation, minimal logs, protected backups, staff confidentiality.
- **Incidents:** DevisMTL notifies the Contractor's privacy officer without delay and within [48] hours of discovery, with the details needed for the Contractor's CAI notice and register (ss. 3.5–3.8).
- **Audits and requests:** reasonable yearly verification; help with access, correction and portability requests; forward direct requests within [5] business days.
- **Sub-processors:** Render, Resend, Twilio (USA) [and Stripe for billing]; equivalent written terms; [30] days' notice of changes with a right to terminate.
- **Outside Quebec (s. 17):** data is hosted in the US. The Contractor must complete a privacy impact assessment; DevisMTL provides a PIA summary on request.
- **End of contract:** CSV export on request within [30] days, then secure destruction within [60] days (backups within [90] days), with written confirmation on request.
