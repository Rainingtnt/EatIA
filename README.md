# EatIA — L'assistant qui ne laisse jamais un client sans réponse

**EatIA** est un assistant conversationnel conçu pour les pizzerias qui veulent arrêter de perdre des clients faute de disponibilité.  
Il prend les commandes, gère les réservations, et répond à vos clients — même quand votre équipe est débordée.

---

## Le problème

Durant les heures de pointe **(19h–21h)**, les pizzerias sont souvent débordées : le four tourne à plein régime, les livreurs s'enchaînent, et les demandes arrivent plus vite que l'équipe ne peut y répondre.

| Indicateur | Donnée |
|---|---|
| Appels manqués en moyenne / mois | **150** |
| Part des appels manqués entre 19h–21h | **43 %** |
| Clients qui abandonnent sans réponse | **+66 %** |
| Appels récupérés grâce à une IA | **jusqu'à 60 %** |

> *Sources : [Slang AI](https://www.slang.ai/post/restaurant-phone-call-statistics), [Hostie AI](https://www.hostie.ai)*

Chaque commande manquée, c'est du chiffre d'affaires perdu. EatIA est là pour que ça n'arrive plus.

---

## Ce qu'EatIA fait pour vous

### Commandes Click & Collect
Vos clients consultent le menu, composent leur panier et valident leur commande en quelques messages — sans appel, sans attente, sans effort de votre côté.

### Réservations
EatIA vérifie les disponibilités en temps réel, choisit la table la plus adaptée et confirme la réservation automatiquement. Vos clients peuvent aussi annuler d'eux-mêmes.

### Toujours disponible
Que ce soit à midi, en plein rush du soir ou à 23h pour réserver pour le lendemain — EatIA répond. En français, en anglais, dans la langue de votre client.

---

## L'impact économique

### Pendant les heures de pointe

| Paramètre | Estimation |
|---|---|
| Commandes récupérées / mois | ~23 |
| Ticket moyen | 20 – 25 € |
| **Revenu récupéré / mois** | **460 – 575 €** |
| **Revenu récupéré / an** | **5 500 – 7 000 €** |

### En dehors des horaires

| Paramètre | Estimation |
|---|---|
| Commandes capturées / mois | 40 – 60 |
| **Revenu récupéré / mois** | **200 – 350 €** |
| **Revenu récupéré / an** | **2 400 – 4 200 €** |

### Total estimé

> **8 000 € à 15 000 € récupérés par an** — en comptant l'upsell automatique et la meilleure conversion globale.

---

## KPIs suivis

Pour mesurer l'efficacité réelle d'EatIA, trois indicateurs clés sont exposés directement sur la landing page et mis à jour en continu :

| Métrique | Valeur cible | Description |
|---|---|---|
| **Panier moyen** | +24 % | Gain mesuré grâce à l'upselling automatique (suggestions de tailles, d'accompagnements) |
| **Coûts API** | 0 € | Le modèle tourne en local via Ollama — aucun coût d'inférence externe |
| **Appels entrants** | −50 % | Réduction estimée du volume d'appels grâce à la disponibilité 24/7 du bot |

Ces métriques sont affichées sous forme de barres de progression sur la **section Performance & ROI** de la landing page (`#roi`), permettant à chaque pizzeria partenaire de visualiser son retour sur investissement en temps réel.

---

## Identité visuelle & personnalité du bot

EatIA a une identité propre, pensée pour inspirer confiance sans jamais se faire passer pour un humain.

**Palette de couleurs**

| Rôle | Couleur | Usage |
|---|---|---|
| Accent principal | `accent-yellow` | CTA, survols, éléments interactifs |
| Accent secondaire | `accent-maroon` | Icônes, variantes, détails |
| Texte atténué | `secondary` | Informations secondaires, horodatage |

L'interface utilise un **thème sombre** (fond noir, typographie sans-serif) pour l'ensemble de l'application conversationnelle — à l'exception de la **CardPage** (menu imprimable), qui adopte volontairement un rendu de restaurant traditionnel : fond crème, bordure épaisse, typographie serif.

**Personnalité du bot**

EatIA est conçu pour être direct et professionnel. Il répond dans la langue du client (français, anglais…), reste factuel sur ce qu'il peut faire, et ne sur-promet jamais. Il ne se présente pas comme un humain et l'indique si on lui pose la question.

---

## Landing page

EatIA dispose d'une **landing page promotionnelle dédiée** (`homePage.tsx`), accessible directement depuis l'interface web. Elle est destinée aux restaurateurs souhaitant découvrir ou présenter la solution, et s'articule autour de quatre sections :

| Section | Ancre | Contenu |
|---|---|---|
| **Hero** | `#Hero` | Accroche principale, promesse produit, boutons CTA |
| **Cas d'usage** | `#usage` | 4 scénarios clés présentés en grille (commande, réservation, annulation, disponibilité) |
| **Performance & ROI** | `#roi` | 3 KPIs avec barres de progression animées |
| **Éthique** | `#ethique` | Engagement éthique détaillé (voir section ci-dessous) |

La landing page ne communique pas avec le backend — c'est un document purement marketing, conçu pour convaincre et orienter vers l'interface de chat.

---

## Comment ça marche

Vos clients écrivent à EatIA sur **Discord** ou via l'**interface web** intégrée à votre site. Le bot comprend leur demande, consulte votre menu en temps réel, gère leur panier et finalise la commande ou la réservation — le tout sans intervention humaine.

Chaque client a sa propre session : son panier, son historique, sa commande. Rien ne se mélange.

---

## Éthique & responsabilité

EatIA est un outil d'automatisation commerciale — pas un compagnon, pas un conseiller de vie. Cette distinction n'est pas anodine, et nous avons réfléchi sérieusement aux risques que tout chatbot commercial peut introduire.

**Effet ELIZA et illusion de compréhension**  
Un bot capable de répondre de manière fluide et contextuelle peut donner l'impression d'une vraie compréhension humaine. EatIA ne cherche pas à entretenir cette illusion : il ne se présente jamais comme un humain, n'utilise pas de formules d'empathie artificielle, et indique clairement ses limites quand une demande dépasse son périmètre (ex. : questions médicales liées aux allergènes complexes → renvoi vers l'équipe humaine).

**Biais algorithmiques**  
Le modèle sous-jacent (Qwen 2.5 via Ollama) peut reproduire des biais présents dans ses données d'entraînement. Dans le contexte d'EatIA, cela se traduit principalement par des risques sur la formulation des réponses ou la hiérarchisation des suggestions. Pour limiter cet effet, le prompt système est explicite, les outils sont contraints par des règles strictes (validation des données, vérification des disponibilités avant toute action), et le modèle tourne en local pour éviter toute dérive liée à des mises à jour externes non maîtrisées.

**Dépendance utilisateur**  
Un bot disponible 24/7 peut inciter certains clients à préférer systématiquement l'interface automatisée à tout contact humain, y compris dans des situations qui le nécessiteraient. EatIA est conçu comme un **complément** à l'équipe, pas un remplacement. Les cas hors périmètre (litiges, allergies sévères, demandes spéciales complexes) sont explicitement renvoyés vers le restaurant via coordonnées directes.

**Données personnelles**  
Zéro donnée personnelle n'est stockée au-delà du strict nécessaire (nom, commande, réservation). Les sessions sont en mémoire et ne persistent pas entre les redémarrages. Aucune donnée ne quitte l'infrastructure locale du restaurant.

**Gestion des allergènes**  
Le bot ne prend aucun risque avec la sécurité alimentaire : les allergènes sont déclarés dans le fichier de configuration du menu et systématiquement communiqués à la demande.

---

## Ce qui distingue EatIA

- **100 % local** — le modèle tourne sur votre infrastructure, vos données ne partent nulle part
- **Zéro donnée personnelle stockée** en dehors de ce qui est strictement nécessaire (nom, commande, réservation)
- **Transparent** — EatIA ne se fait jamais passer pour un humain
- **Multicanal** — Discord et interface web, selon ce qui convient à vos clients

---

## Sources

| # | Source |
|---|---|
| 1 | [Hostie AI — Les IA capturent 60 % des appels manqués](https://hostie.ai/resources/ai-receptionists-capture-60-percent-missed-restaurant-calls-7-9pm) |
| 2 | [Hostie AI — +66 % des clients abandonnent sans réponse](https://www.hostie.ai/blogs/missed-connection-over-two-thirds-of-americans-would-ditch-restaurants-that-dont-answer-the-phone) |
| 3 | [Slang AI — Statistiques appels restaurants](https://www.slang.ai/post/restaurant-phone-call-statistics) |