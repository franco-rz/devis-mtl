"""Bilingual Greater Montreal service industry presets, zones, and follow-up templates."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

DEFAULT_TIERS: list[dict[str, Any]] = [
    {
        "id": "essential",
        "multiplier": 1.0,
        "badge_fr": "",
        "badge_en": "",
        "name_fr": "Essentiel",
        "name_en": "Essential",
        "perks_fr": [
            "Tarif de base standard",
            "Garantie de satisfaction 48 h",
            "Courriel de confirmation",
        ],
        "perks_en": [
            "Standard base service",
            "48h satisfaction guarantee",
            "Confirmation email",
        ],
    },
    {
        "id": "recommended",
        "multiplier": 1.18,
        "badge_fr": "Populaire",
        "badge_en": "Most Popular",
        "name_fr": "Recommandé",
        "name_en": "Recommended",
        "perks_fr": [
            "Finition détaillée incluse",
            "Priorité d'horaire (sous 72 h)",
            "Protection & assurance complète",
        ],
        "perks_en": [
            "Detailed finish included",
            "Priority scheduling (within 72h)",
            "Full protection & insurance",
        ],
    },
    {
        "id": "premium",
        "multiplier": 1.38,
        "badge_fr": "Tout inclus",
        "badge_en": "All-Inclusive",
        "name_fr": "Premium",
        "name_en": "Premium",
        "perks_fr": [
            "Intervention express prioritaire",
            "Garantie prolongée 30 jours",
            "Inspection qualité & suivi VIP",
        ],
        "perks_en": [
            "Priority express crew",
            "30-day extended warranty",
            "VIP quality inspection & follow-up",
        ],
    },
]

DEFAULT_ZONES: list[dict[str, Any]] = [
    {
        "id": "montreal_island",
        "name_fr": "Île de Montréal",
        "name_en": "Island of Montreal",
        "enabled": True,
        "surcharge_cents": 0,
    },
    {
        "id": "laval",
        "name_fr": "Laval",
        "name_en": "Laval",
        "enabled": True,
        "surcharge_cents": 2500,
    },
    {
        "id": "south_shore",
        "name_fr": "Rive-Sud & Montérégie",
        "name_en": "South Shore & Montérégie",
        "enabled": True,
        "surcharge_cents": 3000,
    },
    {
        "id": "north_shore",
        "name_fr": "Rive-Nord, Couronne & Vaudreuil",
        "name_en": "North Shore, Outer Ring & Vaudreuil",
        "enabled": True,
        "surcharge_cents": 3500,
    },
    {
        "id": "quebec_regions",
        "name_fr": "Partout au Québec (Québec, Estrie, Outaouais, Régions)",
        "name_en": "All Quebec Regions (Quebec City, Estrie, Outaouais, Regions)",
        "enabled": True,
        "surcharge_cents": 6500,
    },
]

ZONE_SCOPE_PRESETS: dict[str, dict[str, Any]] = {
    "montreal_only": {
        "id": "montreal_only",
        "name_fr": "Île de Montréal seulement",
        "name_en": "Island of Montreal Only",
        "enabled_zones": ["montreal_island"],
    },
    "greater_montreal": {
        "id": "greater_montreal",
        "name_fr": "Grand Montréal (Montréal + Laval + Rive-Sud + Rive-Nord)",
        "name_en": "Greater Montreal (Montreal + Laval + South & North Shores)",
        "enabled_zones": ["montreal_island", "laval", "south_shore", "north_shore"],
    },
    "all_quebec": {
        "id": "all_quebec",
        "name_fr": "Partout au Québec (Tous les codes postaux G, H, J)",
        "name_en": "All of Quebec (All G, H, J postal codes)",
        "enabled_zones": [
            "montreal_island",
            "laval",
            "south_shore",
            "north_shore",
            "quebec_regions",
        ],
    },
}

DEFAULT_FOLLOWUP_TEMPLATES: list[dict[str, Any]] = [
    {
        "step_index": 0,
        "delay_minutes": 0,
        "channel": "email",
        "enabled": True,
        "label_fr": "Confirmation immédiate",
        "label_en": "Immediate confirmation",
        "subject_fr": "Votre estimation {{service_name}} ({{reference}}) — {{business_name}}",
        "subject_en": "Your {{service_name}} estimate ({{reference}}) — {{business_name}}",
        "body_fr": (
            "Bonjour {{customer_name}},\n\n"
            "Merci d'avoir demandé une estimation auprès de {{business_name}} !\n\n"
            "Référence : {{reference}}\n"
            "Service : {{service_name}}\n"
            "Secteur : {{borough}}\n"
            "Estimation avant taxes : {{range_before_tax}}\n"
            "TPS (5 %) : {{tps_range}}\n"
            "TVQ (9,975 %) : {{tvq_range}}\n"
            "Total estimé (taxes incluses) : {{range_total}}\n\n"
            "Vous pouvez réserver votre plage horaire directement ici :\n"
            "{{booking_url}}\n\n"
            "Questions ? Appelez-nous au {{phone}} ou répondez à ce courriel.\n\n"
            "À bientôt,\n"
            "L'équipe {{business_name}}\n\n"
            "—\n"
            "Conformément à la Loi canadienne anti-pourriel (LCAP), vous pouvez vous désabonner ici : {{optout_url}}"
        ),
        "body_en": (
            "Hi {{customer_name}},\n\n"
            "Thank you for requesting an instant quote from {{business_name}}!\n\n"
            "Reference: {{reference}}\n"
            "Service: {{service_name}}\n"
            "Area: {{borough}}\n"
            "Subtotal estimate: {{range_before_tax}}\n"
            "GST (5%): {{tps_range}}\n"
            "QST (9.975%): {{tvq_range}}\n"
            "Estimated total (taxes included): {{range_total}}\n\n"
            "Ready to lock in your spot? Book directly here:\n"
            "{{booking_url}}\n\n"
            "Questions? Call us at {{phone}} or reply to this email.\n\n"
            "Best regards,\n"
            "{{business_name}}\n\n"
            "—\n"
            "Per Canada's Anti-Spam Legislation (CASL), you may unsubscribe anytime here: {{optout_url}}"
        ),
    },
    {
        "step_index": 1,
        "delay_minutes": 1440,
        "channel": "email",
        "enabled": True,
        "label_fr": "Suivi 24 heures",
        "label_en": "24-hour follow-up",
        "subject_fr": "Des questions sur votre devis {{reference}} ? — {{business_name}}",
        "subject_en": "Questions about your quote {{reference}}? — {{business_name}}",
        "body_fr": (
            "Bonjour {{customer_name}},\n\n"
            "Nous faisons suite à votre demande d'estimation ({{reference}}) pour {{service_name}} dans le secteur {{borough}}.\n\n"
            "Fourchette estimée : {{range_total}} (taxes incluses).\n\n"
            "Nos disponibilités pour cette semaine se remplissent rapidement. Réservez votre visite en 1 minute :\n"
            "{{booking_url}}\n\n"
            "Ou contactez-nous au {{phone}}.\n\n"
            "Cordialement,\n"
            "{{business_name}}\n\n"
            "Se désabonner : {{optout_url}}"
        ),
        "body_en": (
            "Hi {{customer_name}},\n\n"
            "We are following up on your quote ({{reference}}) for {{service_name}} in {{borough}}.\n\n"
            "Estimated total: {{range_total}} (taxes included).\n\n"
            "Our schedule fills up quickly — you can reserve your preferred slot here:\n"
            "{{booking_url}}\n\n"
            "Or give us a call at {{phone}}.\n\n"
            "Warm regards,\n"
            "{{business_name}}\n\n"
            "Unsubscribe: {{optout_url}}"
        ),
    },
    {
        "step_index": 2,
        "delay_minutes": 4320,
        "channel": "email",
        "enabled": True,
        "label_fr": "Rappel 72 heures",
        "label_en": "72-hour reminder",
        "subject_fr": "Votre estimation {{reference}} est toujours valide — {{business_name}}",
        "subject_en": "Your estimate {{reference}} is still valid — {{business_name}}",
        "body_fr": (
            "Bonjour {{customer_name}},\n\n"
            "Un petit rappel que votre estimation {{reference}} ({{range_total}}, taxes incluses) pour {{service_name}} est toujours valide.\n\n"
            "Si votre projet est toujours d'actualité dans le secteur {{borough}}, confirmez votre date ici :\n"
            "{{booking_url}}\n\n"
            "Au plaisir de vous servir !\n"
            "{{business_name}} · {{phone}}\n\n"
            "Se désabonner : {{optout_url}}"
        ),
        "body_en": (
            "Hi {{customer_name}},\n\n"
            "Just a quick reminder that your quote {{reference}} ({{range_total}}, taxes included) for {{service_name}} is still available.\n\n"
            "If you would still like to schedule service in {{borough}}, book online anytime:\n"
            "{{booking_url}}\n\n"
            "Thank you,\n"
            "{{business_name}} · {{phone}}\n\n"
            "Unsubscribe: {{optout_url}}"
        ),
    },
]

PRESETS: dict[str, dict[str, Any]] = {
    "cleaning": {
        "id": "cleaning",
        "icon": "✨",
        "brand_color": "#0F766E",
        "name_fr": "Entretien ménager",
        "name_en": "Residential Cleaning",
        "description_fr": "Appartements 3½–5½, duplex, grand ménage et ménage de déménagement (1er juillet).",
        "description_en": "3½–5½ apartments, duplexes, deep cleaning, and July 1st move-in/move-out cleaning.",
        "services": [
            {
                "id": "residential_cleaning",
                "icon": "✨",
                "name_fr": "Entretien ménager résidentiel",
                "name_en": "Residential Home Cleaning",
                "description_fr": "Nettoyage complet adapté aux logements et plex montréalais.",
                "description_en": "Complete cleaning tailored to Montreal apartments, plexes, and homes.",
                "base_cents": 11500,
                "spread_pct": 12,
                "fields": [
                    {
                        "id": "dwelling_size",
                        "type": "select",
                        "label_fr": "Grandeur du logement",
                        "label_en": "Home size",
                        "default": "4_half",
                        "options": [
                            {
                                "value": "3_half",
                                "label_fr": "3½ (1 chambre)",
                                "label_en": "3½ (1 bedroom)",
                                "price_cents": 0,
                            },
                            {
                                "value": "4_half",
                                "label_fr": "4½ (2 chambres)",
                                "label_en": "4½ (2 bedrooms)",
                                "price_cents": 3000,
                            },
                            {
                                "value": "5_half",
                                "label_fr": "5½ (3 chambres)",
                                "label_en": "5½ (3 bedrooms)",
                                "price_cents": 6000,
                            },
                            {
                                "value": "house_duplex",
                                "label_fr": "Maison / Duplex complet",
                                "label_en": "House / Full Duplex",
                                "price_cents": 11500,
                            },
                        ],
                    },
                    {
                        "id": "cleaning_scope",
                        "type": "select",
                        "label_fr": "Type de ménage",
                        "label_en": "Cleaning type",
                        "default": "regular",
                        "options": [
                            {
                                "value": "regular",
                                "label_fr": "Entretien régulier",
                                "label_en": "Standard cleaning",
                                "price_cents": 0,
                            },
                            {
                                "value": "deep",
                                "label_fr": "Grand ménage en profondeur",
                                "label_en": "Deep cleaning",
                                "price_cents": 8500,
                            },
                            {
                                "value": "move_july1",
                                "label_fr": "Ménage de déménagement (1er juillet / fin de bail)",
                                "label_en": "Move-out / July 1st lease-end cleaning",
                                "price_cents": 12500,
                            },
                        ],
                    },
                    {
                        "id": "bathrooms",
                        "type": "number",
                        "label_fr": "Nombre de salles de bain",
                        "label_en": "Number of bathrooms",
                        "min": 1,
                        "max": 5,
                        "step": 1,
                        "default": 1,
                        "base_included": 1,
                        "unit_cents": 2500,
                        "unit_label_fr": "salle(s) de bain suppl.",
                        "unit_label_en": "extra bathroom(s)",
                    },
                    {
                        "id": "frequency",
                        "type": "select",
                        "label_fr": "Fréquence",
                        "label_en": "Frequency",
                        "default": "one_time",
                        "options": [
                            {
                                "value": "one_time",
                                "label_fr": "Ponctuel (une visite)",
                                "label_en": "One-time visit",
                                "multiplier": 1.0,
                            },
                            {
                                "value": "biweekly",
                                "label_fr": "Aux 2 semaines (-15 %)",
                                "label_en": "Bi-weekly (-15%)",
                                "multiplier": 0.85,
                            },
                            {
                                "value": "weekly",
                                "label_fr": "Hebdomadaire (-25 %)",
                                "label_en": "Weekly (-25%)",
                                "multiplier": 0.75,
                            },
                        ],
                    },
                ],
                "addons": [
                    {
                        "id": "pets",
                        "label_fr": "Présence d'animaux (poils)",
                        "label_en": "Pets / pet hair treatment",
                        "price_cents": 2000,
                    },
                    {
                        "id": "interior_windows",
                        "label_fr": "Lavage des vitres intérieures",
                        "label_en": "Interior window cleaning",
                        "price_cents": 4500,
                    },
                    {
                        "id": "fridge_oven",
                        "label_fr": "Intérieur du réfrigérateur et du four",
                        "label_en": "Inside fridge & oven",
                        "price_cents": 5000,
                    },
                ],
            },
            {
                "id": "post_reno_cleaning",
                "icon": "🧹",
                "name_fr": "Ménage après rénovation",
                "name_en": "Post-Renovation Cleaning",
                "description_fr": "Dépoussiérage fin de gypse, vitres, plinthes et planchers.",
                "description_en": "Fine drywall dust removal, windows, baseboards, and floors.",
                "base_cents": 24000,
                "spread_pct": 15,
                "fields": [
                    {
                        "id": "area_sqft",
                        "type": "number",
                        "label_fr": "Superficie rénovée (pi²)",
                        "label_en": "Renovated area (sq ft)",
                        "min": 300,
                        "max": 4000,
                        "step": 100,
                        "default": 900,
                        "base_included": 500,
                        "unit_cents": 25,
                        "unit_label_fr": "pi² suppl.",
                        "unit_label_en": "extra sq ft",
                    },
                ],
                "addons": [
                    {
                        "id": "interior_windows",
                        "label_fr": "Vitres intérieures et cadrages",
                        "label_en": "Interior windows & frames",
                        "price_cents": 6500,
                    },
                    {
                        "id": "vent_dusting",
                        "label_fr": "Grilles de ventilation et luminaires",
                        "label_en": "Vent covers & light fixtures",
                        "price_cents": 4000,
                    },
                ],
            },
        ],
    },
    "snow_removal": {
        "id": "snow_removal",
        "icon": "❄️",
        "brand_color": "#1D4ED8",
        "name_fr": "Déneigement",
        "name_en": "Snow Removal",
        "description_fr": "Contrats saisonniers, abris Tempo, escaliers extérieurs et épandage d'abrasif.",
        "description_en": "Seasonal contracts, Tempo shelters, exterior stairs, and abrasive spreading.",
        "services": [
            {
                "id": "driveway_snow",
                "icon": "❄️",
                "name_fr": "Déneigement d'entrée résidentielle",
                "name_en": "Residential Driveway Snow Removal",
                "description_fr": "Service fiable dès 5 cm d'accumulation avec suivi par SMS.",
                "description_en": "Reliable clearing from 5 cm accumulation with SMS alerts.",
                "base_cents": 42500,
                "spread_pct": 10,
                "fields": [
                    {
                        "id": "driveway_type",
                        "type": "select",
                        "label_fr": "Taille de l'entrée",
                        "label_en": "Driveway size",
                        "default": "single",
                        "options": [
                            {
                                "value": "single",
                                "label_fr": "Entrée simple (1–2 véhicules)",
                                "label_en": "Single driveway (1–2 cars)",
                                "price_cents": 0,
                            },
                            {
                                "value": "double",
                                "label_fr": "Entrée double (3–4 véhicules)",
                                "label_en": "Double driveway (3–4 cars)",
                                "price_cents": 15000,
                            },
                            {
                                "value": "triple",
                                "label_fr": "Entrée triple / ruelle partagée",
                                "label_en": "Triple driveway / shared lane",
                                "price_cents": 29000,
                            },
                        ],
                    },
                    {
                        "id": "tempo_shelter",
                        "type": "select",
                        "label_fr": "Abri Tempo",
                        "label_en": "Tempo car shelter",
                        "default": "none",
                        "options": [
                            {
                                "value": "none",
                                "label_fr": "Aucun abri Tempo",
                                "label_en": "No Tempo shelter",
                                "price_cents": 0,
                            },
                            {
                                "value": "single_tempo",
                                "label_fr": "Abri Tempo simple (dégagement devant)",
                                "label_en": "Single Tempo shelter",
                                "price_cents": 4500,
                            },
                            {
                                "value": "double_tempo",
                                "label_fr": "Abri Tempo double",
                                "label_en": "Double Tempo shelter",
                                "price_cents": 7500,
                            },
                        ],
                    },
                    {
                        "id": "stairs_walkways",
                        "type": "number",
                        "label_fr": "Escaliers extérieurs & trottoirs",
                        "label_en": "Exterior stairs & walkways",
                        "min": 0,
                        "max": 4,
                        "step": 1,
                        "default": 1,
                        "base_included": 0,
                        "unit_cents": 6500,
                        "unit_label_fr": "accès / escalier(s)",
                        "unit_label_en": "stairway(s) / walkway(s)",
                    },
                    {
                        "id": "plan_type",
                        "type": "select",
                        "label_fr": "Formule",
                        "label_en": "Plan type",
                        "default": "seasonal",
                        "options": [
                            {
                                "value": "seasonal",
                                "label_fr": "Contrat saisonnier (novembre – avril)",
                                "label_en": "Seasonal contract (Nov – Apr)",
                                "multiplier": 1.0,
                            },
                            {
                                "value": "per_storm",
                                "label_fr": "À la carte (par tempête)",
                                "label_en": "Per-storm (on demand)",
                                "multiplier": 0.18,
                            },
                        ],
                    },
                ],
                "addons": [
                    {
                        "id": "abrasive",
                        "label_fr": "Épandage d'abrasif / sel écologique",
                        "label_en": "Eco-salt / abrasive spreading",
                        "price_cents": 8500,
                    },
                    {
                        "id": "city_plow_ridge",
                        "label_fr": "Dégagement du banc de neige municipal",
                        "label_en": "City snowplow ridge clearing",
                        "price_cents": 9500,
                    },
                    {
                        "id": "back_balcony",
                        "label_fr": "Déneigement du balcon arrière",
                        "label_en": "Back balcony snow clearing",
                        "price_cents": 11000,
                    },
                ],
            },
            {
                "id": "roof_snow",
                "icon": "🏠",
                "name_fr": "Déneigement de toiture",
                "name_en": "Roof Snow & Ice Clearing",
                "description_fr": "Toit plat de duplex/triplex ou toit en pente, prévention des infiltrations.",
                "description_en": "Flat plex roofs or pitched roofs, ice dam prevention.",
                "base_cents": 29500,
                "spread_pct": 18,
                "fields": [
                    {
                        "id": "roof_type",
                        "type": "select",
                        "label_fr": "Type de bâtiment",
                        "label_en": "Building type",
                        "default": "duplex",
                        "options": [
                            {
                                "value": "bungalow",
                                "label_fr": "Maison unifamiliale",
                                "label_en": "Single-family home",
                                "price_cents": 0,
                            },
                            {
                                "value": "duplex",
                                "label_fr": "Duplex (toit plat)",
                                "label_en": "Duplex (flat roof)",
                                "price_cents": 8000,
                            },
                            {
                                "value": "triplex",
                                "label_fr": "Triplex (toit plat)",
                                "label_en": "Triplex (flat roof)",
                                "price_cents": 15500,
                            },
                        ],
                    },
                ],
                "addons": [
                    {
                        "id": "ice_dam_steam",
                        "label_fr": "Déglaçage des gouttières et corniches",
                        "label_en": "Gutter & eaves de-icing",
                        "price_cents": 12000,
                    },
                ],
            },
        ],
    },
    "moving": {
        "id": "moving",
        "icon": "📦",
        "brand_color": "#B45309",
        "name_fr": "Déménagement",
        "name_en": "Moving",
        "description_fr": "Déménagement local à Montréal, escaliers extérieurs, emballage et haute saison du 1er juillet.",
        "description_en": "Local Montreal moves, exterior staircases, packing, and July 1st peak season.",
        "services": [
            {
                "id": "local_move",
                "icon": "📦",
                "name_fr": "Déménagement résidentiel local",
                "name_en": "Local Residential Move",
                "description_fr": "Camion équipé, couvertures matelassées, sangles et assurance cargo incluse.",
                "description_en": "Equipped truck, padded blankets, straps, and cargo insurance included.",
                "base_cents": 46000,
                "spread_pct": 15,
                "fields": [
                    {
                        "id": "dwelling_size",
                        "type": "select",
                        "label_fr": "Grandeur du logement",
                        "label_en": "Home size",
                        "default": "4_half",
                        "options": [
                            {
                                "value": "3_half",
                                "label_fr": "3½ (1 chambre)",
                                "label_en": "3½ (1 bedroom)",
                                "price_cents": 0,
                            },
                            {
                                "value": "4_half",
                                "label_fr": "4½ (2 chambres)",
                                "label_en": "4½ (2 bedrooms)",
                                "price_cents": 14000,
                            },
                            {
                                "value": "5_half",
                                "label_fr": "5½ (3 chambres)",
                                "label_en": "5½ (3 bedrooms)",
                                "price_cents": 28000,
                            },
                            {
                                "value": "6_half_plus",
                                "label_fr": "6½ / 7½+ / Maison",
                                "label_en": "6½ / 7½+ / House",
                                "price_cents": 48000,
                            },
                        ],
                    },
                    {
                        "id": "stairs_flights",
                        "type": "number",
                        "label_fr": "Étages sans ascenseur (départ + arrivée)",
                        "label_en": "Walk-up flights of stairs (total)",
                        "min": 0,
                        "max": 8,
                        "step": 1,
                        "default": 2,
                        "base_included": 0,
                        "unit_cents": 4500,
                        "unit_label_fr": "étage(s) / escalier extérieur",
                        "unit_label_en": "flight(s) of stairs",
                    },
                    {
                        "id": "crew_size",
                        "type": "select",
                        "label_fr": "Équipe de déménageurs",
                        "label_en": "Moving crew",
                        "default": "2_movers",
                        "options": [
                            {
                                "value": "2_movers",
                                "label_fr": "2 déménageurs + camion 20 pi",
                                "label_en": "2 movers + 20 ft truck",
                                "price_cents": 0,
                            },
                            {
                                "value": "3_movers",
                                "label_fr": "3 déménageurs + camion 24 pi",
                                "label_en": "3 movers + 24 ft truck",
                                "price_cents": 21000,
                            },
                        ],
                    },
                    {
                        "id": "season",
                        "type": "select",
                        "label_fr": "Période du déménagement",
                        "label_en": "Move season",
                        "default": "regular",
                        "options": [
                            {
                                "value": "regular",
                                "label_fr": "Saison régulière",
                                "label_en": "Regular season",
                                "multiplier": 1.0,
                            },
                            {
                                "value": "july1_peak",
                                "label_fr": "Haute saison (20 juin – 5 juil. / 1er juillet)",
                                "label_en": "Peak season (June 20 – July 5 / July 1st)",
                                "multiplier": 1.35,
                            },
                        ],
                    },
                ],
                "addons": [
                    {
                        "id": "full_packing",
                        "label_fr": "Service d'emballage complet + boîtes",
                        "label_en": "Full packing service + boxes",
                        "price_cents": 24000,
                    },
                    {
                        "id": "appliances",
                        "label_fr": "Manutention d'électroménagers lourds",
                        "label_en": "Heavy appliances handling",
                        "price_cents": 9500,
                    },
                    {
                        "id": "wardrobe_protection",
                        "label_fr": "Boîtes garde-robe & housses de matelas",
                        "label_en": "Wardrobe boxes & mattress covers",
                        "price_cents": 4500,
                    },
                    {
                        "id": "piano",
                        "label_fr": "Objet lourd spécialisé (piano droit / coffre)",
                        "label_en": "Specialty item (upright piano / safe)",
                        "price_cents": 19000,
                    },
                ],
            },
        ],
    },
    "landscaping": {
        "id": "landscaping",
        "icon": "🌿",
        "brand_color": "#15803D",
        "name_fr": "Paysagement",
        "name_en": "Landscaping",
        "description_fr": "Tonte et bordures, taille de haies de cèdres, paillis et ouverture de terrain.",
        "description_en": "Lawn mowing & edging, cedar hedge trimming, mulch, and seasonal yard cleanups.",
        "services": [
            {
                "id": "lawn_care",
                "icon": "🌿",
                "name_fr": "Tonte de pelouse et entretien",
                "name_en": "Lawn Mowing & Yard Maintenance",
                "description_fr": "Coupe propre, bordures nettes et soufflage des allées.",
                "description_en": "Clean mowing, crisp edging, and walkway blowing.",
                "base_cents": 6500,
                "spread_pct": 12,
                "fields": [
                    {
                        "id": "lot_sqft",
                        "type": "number",
                        "label_fr": "Superficie du terrain (pi²)",
                        "label_en": "Lot size (sq ft)",
                        "min": 1000,
                        "max": 25000,
                        "step": 500,
                        "default": 3500,
                        "base_included": 2000,
                        "unit_cents": 2,
                        "unit_label_fr": "pi² suppl.",
                        "unit_label_en": "extra sq ft",
                    },
                    {
                        "id": "frequency",
                        "type": "select",
                        "label_fr": "Fréquence",
                        "label_en": "Frequency",
                        "default": "biweekly",
                        "options": [
                            {
                                "value": "one_time",
                                "label_fr": "Visite ponctuelle",
                                "label_en": "One-time visit",
                                "multiplier": 1.0,
                            },
                            {
                                "value": "biweekly",
                                "label_fr": "Aux 2 semaines (-10 %)",
                                "label_en": "Bi-weekly (-10%)",
                                "multiplier": 0.9,
                            },
                            {
                                "value": "weekly",
                                "label_fr": "Hebdomadaire (-20 %)",
                                "label_en": "Weekly (-20%)",
                                "multiplier": 0.8,
                            },
                        ],
                    },
                ],
                "addons": [
                    {
                        "id": "edging",
                        "label_fr": "Coupe-bordures & soufflage complet",
                        "label_en": "Precision edging & full blow-off",
                        "price_cents": 2000,
                    },
                    {
                        "id": "cedar_hedge",
                        "label_fr": "Taille de haies de cèdres",
                        "label_en": "Cedar hedge trimming",
                        "price_cents": 15000,
                    },
                    {
                        "id": "seasonal_cleanup",
                        "label_fr": "Ouverture / fermeture de terrain (feuilles)",
                        "label_en": "Spring / fall yard cleanup",
                        "price_cents": 18000,
                    },
                    {
                        "id": "mulch",
                        "label_fr": "Ajout de paillis de cèdre (2 verges³)",
                        "label_en": "Cedar mulch installation (2 cu. yd.)",
                        "price_cents": 19500,
                    },
                ],
            },
            {
                "id": "hedge_trimming",
                "icon": "✂️",
                "name_fr": "Taille de haies de cèdres",
                "name_en": "Cedar Hedge Trimming",
                "description_fr": "Taille au cordeau avec ramassage complet des retailles.",
                "description_en": "Precision shaping with full debris haul-away.",
                "base_cents": 18500,
                "spread_pct": 15,
                "fields": [
                    {
                        "id": "hedge_length_ft",
                        "type": "number",
                        "label_fr": "Longueur approximative (pieds linéaires)",
                        "label_en": "Approximate length (linear feet)",
                        "min": 20,
                        "max": 400,
                        "step": 10,
                        "default": 60,
                        "base_included": 40,
                        "unit_cents": 250,
                        "unit_label_fr": "pi lin. suppl.",
                        "unit_label_en": "extra linear ft",
                    },
                    {
                        "id": "hedge_height",
                        "type": "select",
                        "label_fr": "Hauteur de la haie",
                        "label_en": "Hedge height",
                        "default": "medium",
                        "options": [
                            {
                                "value": "low",
                                "label_fr": "Moins de 6 pi",
                                "label_en": "Under 6 ft",
                                "price_cents": 0,
                            },
                            {
                                "value": "medium",
                                "label_fr": "6 à 10 pi",
                                "label_en": "6 to 10 ft",
                                "price_cents": 6500,
                            },
                            {
                                "value": "tall",
                                "label_fr": "Plus de 10 pi (échafaudage)",
                                "label_en": "Over 10 ft (scaffolding)",
                                "price_cents": 14500,
                            },
                        ],
                    },
                ],
                "addons": [
                    {
                        "id": "fertilization",
                        "label_fr": "Fertilisation organique des cèdres",
                        "label_en": "Organic cedar fertilization",
                        "price_cents": 5500,
                    },
                ],
            },
        ],
    },
    "pressure_washing": {
        "id": "pressure_washing",
        "icon": "💦",
        "brand_color": "#0369A1",
        "name_fr": "Lavage à pression",
        "name_en": "Pressure Washing",
        "description_fr": "Façades de duplex/triplex, pavé uni, sable polymère, gouttières et vitres extérieures.",
        "description_en": "Duplex/triplex exteriors, interlock pavers, polymeric sand, gutters, and windows.",
        "services": [
            {
                "id": "exterior_pressure_wash",
                "icon": "💦",
                "name_fr": "Lavage à pression résidentiel",
                "name_en": "Residential Pressure Washing",
                "description_fr": "Nettoyage doux (soft-wash) de revêtement et décapage haute pression du pavé.",
                "description_en": "Soft-wash siding treatment and high-pressure paver restoration.",
                "base_cents": 19500,
                "spread_pct": 12,
                "fields": [
                    {
                        "id": "building_type",
                        "type": "select",
                        "label_fr": "Type de propriété",
                        "label_en": "Property type",
                        "default": "single_home",
                        "options": [
                            {
                                "value": "single_home",
                                "label_fr": "Maison unifamiliale",
                                "label_en": "Single-family home",
                                "price_cents": 0,
                            },
                            {
                                "value": "duplex",
                                "label_fr": "Duplex montréalais",
                                "label_en": "Montreal duplex",
                                "price_cents": 7500,
                            },
                            {
                                "value": "triplex",
                                "label_fr": "Triplex / Multiplex",
                                "label_en": "Triplex / Multiplex",
                                "price_cents": 15000,
                            },
                        ],
                    },
                    {
                        "id": "paver_sqft",
                        "type": "number",
                        "label_fr": "Superficie de pavé uni / béton (pi²)",
                        "label_en": "Paver / concrete area (sq ft)",
                        "min": 0,
                        "max": 2500,
                        "step": 100,
                        "default": 300,
                        "base_included": 0,
                        "unit_cents": 35,
                        "unit_label_fr": "pi²",
                        "unit_label_en": "sq ft",
                    },
                ],
                "addons": [
                    {
                        "id": "polymeric_sand",
                        "label_fr": "Sable polymère + scellant protecteur pavé uni",
                        "label_en": "Polymeric sand + protective paver sealer",
                        "price_cents": 22500,
                    },
                    {
                        "id": "gutter_cleaning",
                        "label_fr": "Nettoyage complet des gouttières",
                        "label_en": "Full gutter cleaning & downspout flush",
                        "price_cents": 13500,
                    },
                    {
                        "id": "exterior_windows",
                        "label_fr": "Lavage des vitres extérieures (eau pure)",
                        "label_en": "Exterior window washing (pure water)",
                        "price_cents": 14000,
                    },
                ],
            },
        ],
    },
    "heat_pump": {
        "id": "heat_pump",
        "icon": "❄️",
        "brand_color": "#0284C7",
        "name_fr": "Thermopompes & Climatisation",
        "name_en": "Heat Pumps & HVAC",
        "description_fr": "Thermopompes murales et centrales haute efficacité (admissible subvention Hydro-Québec LogisVert).",
        "description_en": "High-efficiency wall-mounted & central heat pumps (eligible for Hydro-Québec LogisVert grants).",
        "services": [
            {
                "id": "wall_heat_pump",
                "icon": "❄️",
                "name_fr": "Thermopompe murale (-30 °C)",
                "name_en": "Wall-Mounted Heat Pump (-30°C)",
                "description_fr": "Unité murale grand froid homologuée Energy Star, installation complète avec support mural et test d'étanchéité.",
                "description_en": "Cold-climate Energy Star wall unit, complete installation with wall bracket and leak testing.",
                "base_cents": 320000,
                "spread_pct": 10,
                "fields": [
                    {
                        "id": "capacity",
                        "type": "select",
                        "label_fr": "Capacité (BTU)",
                        "label_en": "Capacity (BTU)",
                        "default": "12000_btu",
                        "options": [
                            {
                                "value": "12000_btu",
                                "label_fr": "12 000 BTU (jusqu'à 800 pi²)",
                                "label_en": "12,000 BTU (up to 800 sq ft)",
                                "price_cents": 0,
                            },
                            {
                                "value": "18000_btu",
                                "label_fr": "18 000 BTU (800 – 1 400 pi²)",
                                "label_en": "18,000 BTU (800 – 1,400 sq ft)",
                                "price_cents": 65000,
                            },
                            {
                                "value": "24000_btu",
                                "label_fr": "24 000 BTU (1 400 – 2 000 pi²)",
                                "label_en": "24,000 BTU (1,400 – 2,000 sq ft)",
                                "price_cents": 125000,
                            },
                        ],
                    },
                    {
                        "id": "indoor_heads",
                        "type": "number",
                        "label_fr": "Nombre de têtes intérieures",
                        "label_en": "Number of indoor heads",
                        "min": 1,
                        "max": 4,
                        "step": 1,
                        "default": 1,
                        "base_included": 1,
                        "unit_cents": 115000,
                        "unit_label_fr": "tête(s) int. suppl.",
                        "unit_label_en": "extra indoor head(s)",
                    },
                ],
                "addons": [
                    {
                        "id": "electrical_panel_upgrade",
                        "label_fr": "Disjoncteur dédié / mise à niveau panneau électrique",
                        "label_en": "Dedicated breaker / electrical panel upgrade",
                        "price_cents": 45000,
                    },
                    {
                        "id": "drain_pump",
                        "label_fr": "Pompe de condensat silencieuse",
                        "label_en": "Quiet condensate drain pump",
                        "price_cents": 27500,
                    },
                    {
                        "id": "extended_warranty_10yr",
                        "label_fr": "Garantie prolongée 10 ans pièces & main-d'œuvre",
                        "label_en": "10-year extended parts & labor warranty",
                        "price_cents": 59000,
                    },
                ],
            },
            {
                "id": "central_heat_pump",
                "icon": "🌡️",
                "name_fr": "Thermopompe centrale haute efficacité",
                "name_en": "High-Efficiency Central Heat Pump",
                "description_fr": "Système central à débit variable pour maison ou plex avec raccordement aux conduits existants.",
                "description_en": "Variable-speed central system for homes or plexes connected to existing ductwork.",
                "base_cents": 680000,
                "spread_pct": 12,
                "fields": [
                    {
                        "id": "tonnage",
                        "type": "select",
                        "label_fr": "Puissance du système",
                        "label_en": "System capacity",
                        "default": "2_ton",
                        "options": [
                            {
                                "value": "2_ton",
                                "label_fr": "2 tonnes (1 200 – 1 800 pi²)",
                                "label_en": "2 tons (1,200 – 1,800 sq ft)",
                                "price_cents": 0,
                            },
                            {
                                "value": "3_ton",
                                "label_fr": "3 tonnes (1 800 – 2 600 pi²)",
                                "label_en": "3 tons (1,800 – 2,600 sq ft)",
                                "price_cents": 110000,
                            },
                            {
                                "value": "4_ton",
                                "label_fr": "4 tonnes (2 600+ pi²)",
                                "label_en": "4 tons (2,600+ sq ft)",
                                "price_cents": 220000,
                            },
                        ],
                    },
                    {
                        "id": "ductwork_state",
                        "type": "select",
                        "label_fr": "État des conduits existants",
                        "label_en": "Existing ductwork condition",
                        "default": "ready",
                        "options": [
                            {
                                "value": "ready",
                                "label_fr": "Conduits existants prêts",
                                "label_en": "Existing ductwork ready",
                                "price_cents": 0,
                            },
                            {
                                "value": "adaptation",
                                "label_fr": "Adaptation / plénum sur mesure",
                                "label_en": "Custom plenum / ductwork adaptation",
                                "price_cents": 85000,
                            },
                        ],
                    },
                ],
                "addons": [
                    {
                        "id": "smart_thermostat",
                        "label_fr": "Thermostat intelligent Wi-Fi",
                        "label_en": "Smart Wi-Fi thermostat",
                        "price_cents": 32000,
                    },
                    {
                        "id": "electrical_panel_upgrade",
                        "label_fr": "Mise à niveau électrique / boîte de coupure",
                        "label_en": "Electrical upgrade / disconnect box",
                        "price_cents": 55000,
                    },
                    {
                        "id": "extended_warranty_10yr",
                        "label_fr": "Garantie prolongée 10 ans pièces & main-d'œuvre",
                        "label_en": "10-year extended parts & labor warranty",
                        "price_cents": 79000,
                    },
                ],
            },
        ],
    },
}


def get_preset(preset_id: str) -> dict[str, Any]:
    """Return a deep copy of a preset by id, raising ValueError if missing."""
    if preset_id not in PRESETS:
        raise ValueError(f"Unknown preset: {preset_id!r}")
    return deepcopy(PRESETS[preset_id])


def list_presets() -> list[dict[str, Any]]:
    """Return deep copies of all presets in display order."""
    order = [
        "cleaning",
        "snow_removal",
        "moving",
        "landscaping",
        "pressure_washing",
        "heat_pump",
    ]
    return [deepcopy(PRESETS[pid]) for pid in order]


def build_default_tenant_config(preset_id: str, charge_taxes: bool = True) -> dict[str, Any]:
    """Construct a complete tenant config_json structure from a preset."""
    preset = get_preset(preset_id)
    return {
        "services": preset["services"],
        "zones": deepcopy(DEFAULT_ZONES),
        "tiers": deepcopy(DEFAULT_TIERS),
        "tax": {
            "charge_taxes": bool(charge_taxes),
            "tps_number": "",
            "tvq_number": "",
        },
        "followup_templates": deepcopy(DEFAULT_FOLLOWUP_TEMPLATES),
        "sms_enabled": False,
        "owner_notifications": True,
    }
