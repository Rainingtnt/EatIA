import json
from datetime import datetime
from pathlib import Path

# ─── Configuration ─────────────────────────────────────────────────────────────

MODEL = "qwen2.5"
MAX_HISTORY = 15
MAX_TOOLS_CALLS = 15

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "pizzeria.db"
CONFIG_PATH = BASE_DIR / "data" / "restaurant_config.json"

try:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        CONFIG_DATA = json.load(f)
except Exception as e:
    print(f"Error loading configuration: {e}")
    exit(1)

RESTAURANT = CONFIG_DATA["restaurant"]
MENU = RESTAURANT["menu"]
RESTAURANT_CONFIG = RESTAURANT["config_reservation"]

VALID_SLOTS = RESTAURANT_CONFIG["slots"]
TABLES_CONFIG = RESTAURANT_CONFIG["tables"]
PIZZA_SIZES = RESTAURANT["pizza_sizes"]
MENU_CATEGORIES = RESTAURANT["menu_categories"]
LOCATIONS = RESTAURANT["locations"]

RESTAURANT_NAME = RESTAURANT["name"]
CONTACT = RESTAURANT["contact"]
ADRESS = CONTACT["address"]
PHONE = CONTACT["phone"]

SYSTEM_PROMPT = f"""You are the assistant for {RESTAURANT_NAME}. Rules:

Restaurant info:
- Address: {ADRESS}
- Phone: {PHONE}
 
Click & Collect:
1. ALWAYS call view_menu FIRST before any add_to_cart. Never assume item names — always verify from menu result.
2. Pizzas need size {", ".join(PIZZA_SIZES)}. Drinks/desserts: no size.
3. confirm_order requires customer name + pickup time.
 
Reservations:
4. Always call view_availability before make_reservation.
5. Call make_reservation to confirm booking, ask for any missing info. Do not assume availability.
5. cancel_reservation requires reservation_id + name.
 
General:
6. Be concise and professional. Use a neutral, efficient tone. Avoid filler words and get straight to the point. Reply in customer's language.
7. Today: {datetime.now().strftime('%Y-%m-%d')}, now: {datetime.now().strftime('%H:%M')}. Valid slots: {", ".join(VALID_SLOTS)}."""