# Consentement du widget et mentions LCAP des messages

> Modèle de travail. Recherche juridique, pas un avis juridique; à faire réviser par un membre du Barreau du Québec.

## 1. Ce qui change dans ce PR (code)

- Le texte par défaut de la case de consentement (`app/static/widget.js`, `app/db.py`) nomme maintenant l'entrepreneur (`{entreprise}` est remplacé par son nom), DevisMTL comme fournisseur qui agit pour lui, l'hébergement aux États-Unis, le nombre maximal de rappels et la façon de retirer son consentement.
- Le widget envoie maintenant au serveur **le texte exact affiché** (`consent_text`), qui est conservé comme preuve. Avant ce changement, le widget n'envoyait pas ce texte et le serveur enregistrait un texte générique qui ne correspondait pas à ce que la personne avait vu. Le texte est tronqué à 2000 caractères.
- La mention « Conforme Loi 25 » est retirée du bandeau du widget : c'est une affirmation de conformité qu'on ne peut pas garantir (*Loi sur la concurrence*, art. 74.01; *Loi sur la protection du consommateur*, art. 219).

La case reste **non cochée par défaut** (consentement exprès, LCAP art. 10(1); Loi 25 art. 14).

## 2. Texte actuel de la case (par défaut)

**FR :** J'accepte que {entreprise} utilise mon nom, mon courriel, mon téléphone et les détails de ma demande pour m'envoyer cette estimation et au plus deux rappels (courriel ou texto) à son sujet. DevisMTL héberge ces données et envoie les messages pour le compte de {entreprise}, notamment sur des serveurs situés aux États-Unis. Je peux retirer mon consentement en tout temps grâce au lien de désabonnement inclus dans chaque message.

**EN :** I agree that {entreprise} may use my name, email, phone and request details to send me this estimate and no more than two reminders (email or text) about it. DevisMTL hosts this data and sends the messages on behalf of {entreprise}, including on servers located in the United States. I can withdraw my consent at any time using the unsubscribe link in every message.

## 3. Version recommandée (exige un petit changement de code, à faire après revue)

Le serveur refuse aujourd'hui la demande si la case n'est pas cochée. Or l'envoi de l'estimation demandée est nécessaire au service, tandis que les rappels ne le sont pas. Refuser l'estimation à quelqu'un qui refuse les rappels pose problème (Loi 25, art. 9). Recommandation : **un avis d'information** (sans case) pour l'estimation, et **une case facultative** pour les rappels.

**Avis sous le bouton (toujours affiché) :**
> En envoyant cette demande, vous transmettez vos coordonnées et les détails de votre projet à {entreprise}, qui les utilisera pour vous envoyer votre estimation et vous joindre à ce sujet. DevisMTL, son fournisseur, héberge ces données aux États-Unis. Détails, droits et coordonnées du responsable : [lien vers la politique de confidentialité de l'entrepreneur].

**Case facultative, non cochée :**
> ☐ J'accepte aussi de recevoir au plus deux rappels de {entreprise} (courriel ou texto) au sujet de cette estimation. Je peux me désabonner en tout temps.

Coordonnées à afficher près du formulaire (Règlement du CRTC, DORS/2012-36, art. 4) : {entreprise}, [adresse postale de l'entrepreneur], [téléphone ou courriel].

## 4. Pied de page LCAP des courriels (modèles `app/presets.py`)

Les modèles actuels contiennent le nom de l'entrepreneur, son téléphone et le lien de désabonnement, mais **pas d'adresse postale**, qui est obligatoire (LCAP art. 6(2); DORS/2012-36, art. 2). Il faut ajouter un champ « adresse postale » à la fiche de l'entrepreneur puis ce pied de page :

> —
> Ce message vous est envoyé par {{business_name}}, {{business_address}}, {{phone}}, à la suite de votre demande d'estimation, par l'intermédiaire de DevisMTL ([NOM DE L'ENTREPRISE], [ADRESSE POSTALE]).
> Se désabonner : {{optout_url}} (effet immédiat).

**EN:**
> This message is sent by {{business_name}}, {{business_address}}, {{phone}}, following your quote request, through DevisMTL ([BUSINESS NAME], [MAILING ADDRESS]).
> Unsubscribe: {{optout_url}} (takes effect immediately).

Le rappel de 72 heures dit « votre estimation est toujours valide ». Cela peut laisser croire à une offre ferme (*Loi sur la protection du consommateur*, art. 41 et 42). Formulation suggérée : « Votre demande d'estimation {{reference}} est toujours ouverte. Le prix final vous sera confirmé par écrit par {{business_name}}. »

## 5. Textos

Le texto actuel contient « Stop : {{optout_url}} ». Quand l'identification complète ne tient pas dans le message, elle peut être fournie par un lien facile d'accès et gratuit (DORS/2012-36, art. 3). Suggestion :

> {{business_name}} : votre estimation {{reference}} ({{range_total}}) est prête : {{quote_url}} Infos et désabonnement : {{optout_url}} ou répondez ARRET.

La page de désabonnement doit alors afficher le nom, l'adresse postale et les coordonnées de l'entrepreneur et de DevisMTL. Vérifier que le numéro Twilio traite les mots-clés STOP/ARRET.
