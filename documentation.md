# EatAI Bot — Documentation

EatAI Bot repose sur une architecture LLM + outils : le modèle de langage (Ollama) joue le rôle de cerveau conversationnel, tandis qu'un ensemble d'outils Python lui permettent d'agir concrètement sur les données (menu, panier, réservations).

---

## Table des matières
1. [Structure des fichiers](#structure-des-fichiers)
2. [Configuration](#configuration)
3. [Fichiers de données](#fichiers-de-données)
4. [Base de données](#base-de-données)
5. [Gestion de l'historique](#gestion-de-lhistorique)
6. [Outils disponibles (Tools)](#outils-disponibles-tools)
   - [Click & Collect](#click--collect)
   - [Réservations](#réservations)
7. [Boucle de conversation](#boucle-de-conversation)
8. [Prompt système](#prompt-système)
9. [Interfaces d'accès](#interfaces-daccès)
    - [Interface Web](#interface-web-react--flask)
    - [Bot Discord](#bot-discord)
10. [Commandes utilisateur](#commandes-utilisateur)
11. [Flux d'appels typiques](#flux-dappels-typiques)
12. [Gestion des erreurs](#gestion-des-erreurs)
13. [Frontend — Application React](#frontend--application-react)
    - [Stack technique](#stack-technique)
    - [HomePage](#homepage)
    - [ChatPage](#chatpage)
    - [CardPage](#cardpage)

## Structure des fichiers

```
project/
├── backend/
│   ├── data/
│   │   ├── restaurant_config.json   # Menu, tables, créneaux, contact
│   │   └── pizzeria.db              # Base SQLite (générée au démarrage)
│   └── src/
│        ├── ai_engine.py             # Sessions, boucle LLM, dispatch des tools
│        ├── api.py                   # Serveur Flask (interface web)
│        ├── bot.py                   # Bot Discord
│        ├── config.py                # Constantes, chargement config, system prompt
│        ├── database.py              # Initialisation SQLite
│        ├── tools.py                 # Implémentations des outils + schémas TOOLS
│        ├── utils.py                 # Helpers date/heure
│        └── main.py                  # Point d'entrée CLI (debug/dev)
├── frontend/
│   ├── src/                         # Application React/Vite
│   ├── index.html
│   ├── package.json
│   └── vite.config.ts
├── requirements.txt
└── .env                             # DISCORD_TOKEN
```

---

## Configuration

Toutes les constantes sont centralisées dans `config.py`, chargées depuis `restaurant_config.json` au démarrage.

| Constante | Valeur par défaut | Description |
|---|---|---|
| `MODEL` | `"qwen2.5"` | Modèle Ollama utilisé |
| `DB_PATH` | `../data/pizzeria.db` | Chemin vers la base SQLite |
| `CONFIG_PATH` | `../data/restaurant_config.json` | Configuration du restaurant |
| `MAX_HISTORY` | `15` | Nombre max de messages conservés par session |
| `MAX_TOOLS_CALLS` | `15` | Nombre max d'appels d'outils par tour |

Variables extraites automatiquement du fichier de config : `MENU`, `PIZZA_SIZES`, `MENU_CATEGORIES`, `LOCATIONS`, `VALID_SLOTS`, `TABLES_CONFIG`, `RESTAURANT_NAME`, `ADRESS`, `PHONE`.

---

## Fichiers de données

### `restaurant_config.json`

Fichier unique contenant toute la configuration du restaurant : menu, tables, créneaux, contact.

```json
{
  "restaurant": {
    "name": "Aux mille saveurs",
    "contact": { "address": "...", "phone": "..." },
    "pizza_sizes": ["small", "medium", "large"],
    "menu_categories": ["pizza", "drink", "dessert"],
    "locations": ["dining_room", "terrace"],
    "config_reservation": {
      "slots": ["12:00", "12:30", "..."],
      "tables": [
        { "id": 1, "capacity": 2, "location": "dining_room", "label": "Table 1" }
      ]
    },
    "menu": [
      {
        "name": "margherita",
        "category": "pizza",
        "prices": { "small": 7.5, "medium": 9.5, "large": 12.5 },
        "ingredients": ["tomato", "mozzarella", "basil"],
        "allergens": ["lactose", "gluten"],
        "available": true,
        "tags": ["classic", "vegetarian"]
      },
      {
        "name": "coca-cola",
        "category": "drink",
        "prices": 2.5,
        "available": false
      }
    ]
  }
}
```

- **Pizzas** : `prices` est un objet `{ small, medium, large }`.
- **Boissons / desserts** : `prices` est un nombre direct.
- Le champ `available: false` empêche l'ajout au panier via `add_to_cart`.

---

## Base de données

SQLite initialisée automatiquement au démarrage via `init_db()` dans `database.py`. Les tables sont créées si elles n'existent pas, et `restaurant_tables` est synchronisée depuis `restaurant_config.json` à chaque démarrage (`INSERT OR REPLACE`).

### Tables

#### `orders`
| Colonne | Type | Description |
|---|---|---|
| `id` | INTEGER PK | Identifiant de commande |
| `name` | TEXT | Nom du client |
| `time` | TEXT | Heure de retrait (HH:MM) |
| `date` | TEXT | Date de retrait (YYYY-MM-DD) |
| `total` | REAL | Montant total |

#### `order_items`
| Colonne | Type | Description |
|---|---|---|
| `id` | INTEGER PK | — |
| `order_id` | INTEGER FK | Référence vers `orders` |
| `name` | TEXT | Nom de l'article |
| `size` | TEXT | Taille (`NULL` pour non-pizza) |
| `quantity` | INTEGER | Quantité |
| `price` | REAL | Prix total de la ligne |

#### `restaurant_tables`
| Colonne | Type | Description |
|---|---|---|
| `id` | INTEGER PK | — |
| `capacity` | INTEGER | Nombre de couverts max |
| `location` | TEXT | Zone (`dining_room`, `terrace`) |
| `label` | TEXT | Libellé affiché (ex. "Table 1") |

#### `reservations`
| Colonne | Type | Description |
|---|---|---|
| `id` | INTEGER PK | Identifiant de réservation |
| `table_id` | INTEGER FK | Référence vers `restaurant_tables` |
| `name` | TEXT | Nom du client |
| `date` | TEXT | Date (YYYY-MM-DD) |
| `time` | TEXT | Heure (HH:MM) |
| `guests` | INTEGER | Nombre de convives |
| `status` | TEXT | `confirmed` ou `cancelled` |

---

## Gestion de l'historique

Les sessions sont stockées en mémoire dans `ai_engine.py` dans un dictionnaire `sessions` indexé par `user_id`. Chaque session contient :

```python
sessions[user_id] = {
    "cart": [],
    "history": [{"role": "system", "content": SYSTEM_PROMPT}, ...]
}
```

Les sessions sont isolées : chaque utilisateur Discord ou client web a son propre panier et son propre historique.

### `trim_history(session_history)`

Appelée à chaque tour avant d'ajouter le message utilisateur. Conserve uniquement les `MAX_HISTORY` derniers messages (hors prompt système). Si le premier message conservé après trim est de rôle `tool`, il est retiré pour éviter un historique incohérent.

---

## Outils disponibles (Tools)

Définis dans `tools.py`. Chaque outil a une implémentation Python et un schéma JSON pour le LLM. Les outils qui accèdent au panier reçoivent la session en paramètre (voir `SESSION_AWARE_FUNCTIONS`).

```python
SESSION_AWARE_FUNCTIONS = {"view_cart", "add_to_cart", "remove_from_cart", "clear_cart", "confirm_order"}
```

### Click & Collect

#### `view_menu(category?)`

Retourne les articles du menu, filtrés par catégorie si précisée.

| Paramètre | Type | Requis | Valeurs possibles |
|---|---|---|---|
| `category` | string | Non | `pizza`, `drink`, `dessert` |

**Retour (succès)** : `{ status: "success", menu: [...] }`

> **Règle LLM** : toujours appeler `view_menu` avant tout `add_to_cart`.

---

#### `add_to_cart(name, quantity, size?)`

Ajoute un article au panier ou incrémente la quantité si déjà présent. Refuse les articles indisponibles (`available: false`).

| Paramètre | Type | Requis | Notes |
|---|---|---|---|
| `name` | string | Oui | Comparaison case-insensitive avec le menu |
| `quantity` | integer | Oui | Doit être > 0 |
| `size` | string | Conditionnel | Requis pour les pizzas uniquement (`small`, `medium`, `large`) |

**Cas d'erreur** : article introuvable, article indisponible, taille manquante pour une pizza, taille fournie pour un non-pizza, quantité invalide.

---

#### `view_cart()`

Affiche le contenu du panier et le total.

**Retour** : `{ status, message?, content: [...], total: float }`

---

#### `remove_from_cart(name, size?, quantity)`

Réduit la quantité d'un article dans le panier, ou le supprime si la quantité atteint zéro.

| Paramètre | Type | Requis |
|---|---|---|
| `name` | string | Oui |
| `size` | string | Conditionnel (pizzas) |
| `quantity` | integer | Oui |

---

#### `clear_cart()`

Vide entièrement le panier. À n'appeler que si le client le demande explicitement.

---

#### `confirm_order(name, time, date)`

Finalise la commande : valide les données, insère en base, vide le panier.

| Paramètre | Type | Requis | Format |
|---|---|---|---|
| `name` | string | Oui | — |
| `time` | string | Oui | `HH:MM` (doit être un slot valide) |
| `date` | string | Oui | `YYYY-MM-DD` |

**Validations** : panier non vide, date/heure dans le futur, slot valide.

---

### Réservations

#### `view_availability(date, time?, location?, guests?)`

Vérifie les tables disponibles pour une date donnée, avec filtres optionnels.

| Paramètre | Type | Requis | Format / Valeurs |
|---|---|---|---|
| `date` | string | Oui | `YYYY-MM-DD` |
| `time` | string | Non | `HH:MM` — si absent, tous les slots sont retournés |
| `location` | string | Non | `dining_room`, `terrace` |
| `guests` | integer | Non | Filtre sur la capacité minimale |

**Retour** :
```json
{
  "status": "success",
  "date": "2025-06-01",
  "availability": {
    "12:00": { "available": true, "free_table_count": 3, "max_capacity": 6, "locations": ["dining_room"] },
    "12:30": { "available": false, "free_table_count": 0, "max_capacity": 0, "locations": [] }
  }
}
```

> **Règle LLM** : toujours appeler `view_availability` avant `make_reservation`.

---

#### `make_reservation(name, date, time, guests, location?)`

Réserve la table disponible la plus petite correspondant aux critères.

| Paramètre | Type | Requis |
|---|---|---|
| `name` | string | Oui |
| `date` | string | Oui |
| `time` | string | Oui |
| `guests` | integer | Oui |
| `location` | string | Non |

**Retour (succès)** :
```json
{
  "status": "success",
  "reservation_id": 42,
  "details": { "name": "...", "date": "...", "time": "...", "guests": 4, "table": "Table 4", "location": "dining_room" }
}
```

---

#### `cancel_reservation(reservation_id, name)`

Annule une réservation (passe le statut à `cancelled`). Vérifie que l'`id` correspond bien au `name` fourni.

| Paramètre | Type | Requis |
|---|---|---|
| `reservation_id` | integer | Oui |
| `name` | string | Oui |

---

## Boucle de conversation

Implémentée dans `ai_engine.py`, la fonction `chat_step(user_id, user_input)` est le point d'entrée unique partagé par toutes les interfaces.

```
chat_step(user_id, user_input)
│
├── get_session(user_id)        ← crée la session si inexistante
├── trim_history(session)
├── Ajoute le message user à l'historique
│
└── Boucle (max MAX_TOOLS_CALLS itérations) :
    ├── ollama.chat(model, messages, tools)
    ├── Ajoute la réponse assistant à l'historique
    │
    ├── Si pas de tool_calls → retourne le contenu texte
    │
    └── Pour chaque tool call :
        ├── Vérifie que la fonction existe dans AVAILABLE_FUNCTIONS
        ├── Injecte la session si fn dans SESSION_AWARE_FUNCTIONS
        ├── Exécute avec les arguments fournis
        ├── Ajoute le résultat (role: "tool") à l'historique
        └── Continue la boucle
```

Si `MAX_TOOLS_CALLS` est atteint sans réponse finale, retourne un message d'erreur invitant à réessayer.

---

## Prompt système

Défini dans `config.py`, injecté comme premier message `system` de chaque session. Il est généré dynamiquement à l'import du module (date et heure courantes incluses).

```python
SYSTEM_PROMPT = f"""You are the assistant for {RESTAURANT_NAME}. Rules:

Restaurant info:
- Address: {ADRESS}
- Phone: {PHONE}

Click & Collect:
1. ALWAYS call view_menu FIRST before any add_to_cart. Never assume item names.
2. Pizzas need size {", ".join(PIZZA_SIZES)}. Drinks/desserts: no size.
3. confirm_order requires customer name + pickup time.

Reservations:
4. Always call view_availability before make_reservation.
5. Call make_reservation to confirm booking, ask for any missing info.
6. cancel_reservation requires reservation_id + name.

General:
7. Be concise and professional. Reply in customer's language.
8. Today: {datetime.now().strftime('%Y-%m-%d')}, now: {datetime.now().strftime('%H:%M')}.
   Valid slots: {", ".join(VALID_SLOTS)}."""
```

---

## Interfaces d'accès

### Interface Web (React + Flask)

Le backend expose une API REST via `api.py` (Flask). Le frontend React/Vite communique avec ce serveur.

#### Endpoint

```
POST /chat
Content-Type: application/json

{ "message": "Je veux une margherita large" }
```

**Réponse** :
```json
{ "reply": "J'ai ajouté une Margherita Large à votre panier." }
```

#### Démarrage

```bash
# Backend
cd backend
python src/api.py          # Lance Flask sur 0.0.0.0:5000

# Frontend
cd frontend
npm install
npm run dev                # Lance Vite sur localhost (port par défaut : 5173)
```

---

### Bot Discord

Géré par `bot.py` via la bibliothèque `discord.py`. Chaque utilisateur Discord obtient une session isolée identifiée par son `message.author.id`.

#### Configuration

Créer un fichier `.env` à la racine du projet :

```env
DISCORD_TOKEN=your_discord_bot_token_here
```

#### Démarrage

```bash
cd backend
python src/bot.py
```

#### Comportement

- `init_db()` est appelée au démarrage du bot (`on_ready`).
- Chaque message utilisateur est traité de manière asynchrone via `asyncio.to_thread` pour ne pas bloquer la boucle Discord.
- Les réponses dépassant 2000 caractères (limite Discord) sont automatiquement découpées en plusieurs messages.
- Les messages des bots sont ignorés (`message.author.bot`).

#### Commandes Discord

| Commande | Effet |
|---|---|
| `/reset` | Vide le panier et réinitialise l'historique de la session |

---

## Commandes utilisateur (CLI — `main.py`)

Point d'entrée de développement en ligne de commande. Permet de tester le bot sans passer par l'interface web ou Discord.

| Commande | Effet |
|---|---|
| `/exit` | Quitte le programme |
| `/reset` | Vide le panier et réinitialise l'historique |
| `/print` | Affiche l'historique complet et le panier en JSON de toute les sessions |
| `/switch` | Change d'utilisateur (session) |

---

## Flux d'appels typiques

### Commande Click & Collect

```
User: "Je veux une margherita large"
  → view_menu(category="pizza")
  → add_to_cart(name="margherita", quantity=1, size="large")
User: "Confirme pour Alice à 12h30 demain"
  → confirm_order(name="Alice", time="12:30", date="YYYY-MM-DD")
```

### Réservation

```
User: "Je voudrais réserver pour 4 personnes samedi à 19h"
  → view_availability(date="YYYY-MM-DD", time="19:00", guests=4)
  → make_reservation(name="...", date="YYYY-MM-DD", time="19:00", guests=4)
```

### Annulation

```
User: "Annuler la réservation 12 au nom de Dupont"
  → cancel_reservation(reservation_id=12, name="dupont")
```

---

## Gestion des erreurs

Chaque outil retourne systématiquement un objet avec un champ `status` :

```python
{"status": "success", ...}
{"status": "error", "message": "Description de l'erreur"}
```

Les erreurs sont propagées au LLM via l'historique — il peut alors demander une correction à l'utilisateur ou adapter son comportement.

---

## Frontend — Application React

### Stack technique

| Outil | Rôle |
|---|---|
| React + Vite | Framework UI et bundler |
| React Router DOM | Gestion du routing côté client |
| Tailwind CSS | Styles utilitaires (thème sombre personnalisé) |
| React Icons (`react-icons`) | Icônes (`FiSend`, `FiArrowLeft`, `FiArrowRight`, etc.) |

Le thème Tailwind utilise des variables personnalisées :

| Variable | Usage |
|---|---|
| `accent-yellow` | Couleur principale — CTA, survols, accents |
| `accent-maroon` | Couleur secondaire — icônes, variantes |
| `secondary` | Texte atténué (gris clair) |

---

### HomePage

**Fichier** : `frontend/src/pages/homePage.tsx`

Page d'accueil marketing présentant EatIA. Elle ne communique pas avec le backend.

#### Sections

| Section | Ancre | Description |
|---|---|---|
| Header / Logo | — | Logo EatIA + navigation principale |
| Hero | `#Hero` | Titre, accroche, boutons CTA |
| Cas d'Usage | `#usage` | 4 cas d'usage présentés en grille |
| Performance & ROI | `#roi` | 3 KPIs avec barres de progression |
| Éthique | `#ethique` | Bloc engagement éthique |

#### KPIs affichés

| Métrique | Valeur | Description |
|---|---|---|
| Panier Moyen | +24% | Upselling intelligent |
| Coûts API | 0€ | Modèle local via Ollama |
| Appels entrants | -50% | Disponibilité 24/7 |

---

### ChatPage

**Fichier** : `frontend/src/pages/chatPage.tsx`

Interface de conversation entre l'utilisateur et le bot. Communique avec le backend Flask via `POST /chat`.

#### État local

| State | Type | Description |
|---|---|---|
| `input` | `string` | Contenu du champ de saisie |
| `messages` | `Array<{ text, sender }>` | Historique affiché des messages |

Le champ `sender` vaut `"user"` ou `"bot"` et détermine l'alignement et le style de la bulle.

#### Flux d'envoi (`sendMessage`)

```
1. Vérifie que input n'est pas vide
2. Ajoute le message user à messages (affichage immédiat)
3. Vide le champ input
4. POST /chat  { message: userInput }
5. Ajoute la réponse bot (data.reply) à messages
6. En cas d'erreur réseau → log console (pas de message d'erreur affiché)
```

#### Appel API

```typescript
POST http://localhost:5000/chat
Content-Type: application/json
Body: { "message": string }

Réponse: { "reply": string }
```

> Le bot est initialisé avec un message de bienvenue côté frontend (non issu du backend) : `"Bonjour ! Comment puis-je vous aider aujourd'hui ?"`

#### Rendu des messages

- **Messages utilisateur** : bulle alignée à droite, fond `white/10`, bord arrondi `rounded-tr-none`.
- **Messages bot** : texte simple aligné à gauche, couleur `secondary`, pas de bulle.

---

### CardPage

**Fichier** : `frontend/src/pages/cardPage.tsx`

Affiche la carte du restaurant sous forme de menu imprimable. Les données sont lues directement depuis `restaurant_config.json` importé statiquement (pas d'appel backend).

#### Rendu des articles

- **Prix** : si `prices` est un objet (pizza), affiche `prices.medium` ; sinon affiche directement la valeur numérique. Format : `X.XX€`.
- **Indisponible** : l'article est affiché avec `opacity-40` et un badge rouge `"Momentanément épuisé"`.
- **Ingrédients** : affichés en italique, joints par `, `.

#### Style visuel

La page adopte un rendu de menu de restaurant imprimable : fond crème (`#fdfaf1`), bordure épaisse (`border-8`), typographie serif, espacement généreux. Elle contraste volontairement avec le reste de l'app (fond noir, sans-serif).

