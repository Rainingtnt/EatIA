import sqlite3
from config import DB_PATH, MENU, VALID_SLOTS, LOCATIONS, PIZZA_SIZES, MENU_CATEGORIES
from utils import is_future_datetime, is_future_date

# ─── Click & Collect Tools ──────────────────────────────────

def view_menu(category: str = None):
    try:
        if category:
            menu = [item for item in MENU if item.get('category') == category]
        else:
            menu = MENU

        return {"status": "success", "menu": menu}
    except Exception as e:
        return {"status": "error", "message": f"Could not load menu: {str(e)}"}

def view_cart(session: dict):
    cart = session["cart"]
    if not cart:
        return {"status": "success", "message": "The cart is empty.", "content": [], "total": 0.0}
    
    total = round(sum(item['total_price'] for item in cart), 2)
    return {"status": "success", "content": cart, "total": total}

def add_to_cart(session: dict, name: str, quantity: int = 1, size: str = None):
    cart = session["cart"]
    name = name.lower()

    item = next((i for i in MENU if i["name"].lower() == name), None)
    if not item:
        return {"status": "error", "message": f"Item '{name}' not found in menu."}
    
    if not item["available"]:
        return {"status": "error", "message": f"Item '{name}' is not available."}

    if item.get("category") == "pizza":
        if not size:
            return {"status": "error", "message": f"Size is required for {name}. Available: {', '.join(item['prices'].keys())}"}
        if size not in item["prices"]:
            return {"status": "error", "message": f"Invalid size '{size}' for {name}. Use: {', '.join(item['prices'].keys())}"}
        price = item["prices"][size]

    else:
        if size:
            return {"status": "error", "message": f"Size should not be provided for {name}."}
        price = item["prices"]

    if quantity <= 0:
        return {"status": "error", "message": "Quantity must be a positive integer."}
    
    existing_item = next((i for i in cart if i['name'] == name and i.get('size') == size), None)

    label = f"{name} ({size})" if size else name

    if existing_item:
        existing_item['quantity'] += quantity
        existing_item['total_price'] = round(existing_item['unit_price'] * existing_item['quantity'], 2)

        return {"status": "success", "message": f"Updated {label} quantity to {existing_item['quantity']}"}
    else:
        cart.append({
            "name": name,
            "size": size,
            "quantity": quantity,
            "unit_price": price,
            "total_price": round(price * quantity, 2)
        })
        return {"status": "success", "message": f"Added {quantity}x {label} to cart."}

def remove_from_cart(session: dict, name: str, size: str = None, quantity: int = 1):
    cart = session["cart"]
    name = name.lower()

    if quantity <= 0:
        return {"status": "error", "message": "Quantity to remove must be a positive integer."}
    
    article = next((i for i in MENU if i["name"].lower() == name), None)

    if not article:
        return {"status": "error", "message": f"Item '{name}' not found in menu."}

    if article.get("category") == "pizza" and not size:
        return {"status": "error", "message": "Size is required for pizzas."}
    
    if article.get("category") != "pizza" and size:
        return {"status": "error", "message": "Size should not be provided for non-pizza items."}

    item_in_cart = next((i for i in cart if i['name'] == name and i.get('size') == size), None)

    label = f"{name} ({size})" if size else name

    if not item_in_cart:
        return {"status": "error", "message": f"Item '{label}' not found in cart."}

    if item_in_cart['quantity'] > quantity:
        item_in_cart['quantity'] -= quantity
        item_in_cart['total_price'] = round(item_in_cart['unit_price'] * item_in_cart['quantity'], 2)
        return {"status": "success", "message": f"Reduced {label} quantity by {quantity}. Remaining: {item_in_cart['quantity']}."}

    elif item_in_cart['quantity'] == quantity:
        session["cart"] = [i for i in session["cart"] if not (i['name'] == name and i.get('size') == size)]
        return {"status": "success", "message": f"Removed {item_in_cart['quantity']}x {label} from cart."}
    else:
        return {"status": "error", "message": f"Cannot remove {quantity}x {label} as only {item_in_cart['quantity']} in cart."}

def clear_cart(session: dict):
    session["cart"].clear()
    return {"status": "success", "message": "Cart has been cleared."}

def confirm_order(session: dict, name: str, time: str, date: str):
    cart = session["cart"]

    if not cart:
        return {"status": "error", "message": "Cannot confirm an empty cart."}

    if not is_future_datetime(date, time):
        return {"status": "error", "message": "Cannot confirm order for a past date/time."}

    if time not in VALID_SLOTS:
        return {"status": "error", "message": f"Invalid time slot. Valid values: {', '.join(VALID_SLOTS)}"}

    total = round(sum(item['total_price'] for item in cart), 2)
    summary = cart
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO orders (name, time, date, total) VALUES (?, ?, ?, ?)", 
                (name, time, date, total))
            
            order_id = cursor.lastrowid

            for item in cart:
                cursor.execute("INSERT INTO order_items (order_id, name, size, quantity, price) VALUES (?, ?, ?, ?, ?)", 
                    (order_id, item['name'], item.get('size'), item['quantity'], item['total_price']))
            
            conn.commit()
            cart = []

            return {"status": "success", "order_id": order_id, "summary": summary, "total": total, "pickup_time": f"{date} {time}"}
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}

# ─── Reservations Tools ──────────────────────────────────────

def view_availability(date: str, time: str = None, location: str = None, guests: int = None):
    if location and location not in LOCATIONS:
        return {"status": "error", "message": f"Invalid location. Valid values: {', '.join(LOCATIONS)}"}

    if guests is not None and guests <= 0:
        return {"status": "error", "message": "Number of guests must be a positive integer."}

    if time:
        if not is_future_datetime(date, time):
            return {"status": "error", "message": "Cannot check availability for a past date/time."}
    else:
        if not is_future_date(date):
            return {"status": "error", "message": "Cannot check availability for a past date."}
        
    if time and time not in VALID_SLOTS:
        return {"status": "error", "message": f"Invalid time slot. Valid values: {', '.join(VALID_SLOTS)}"}

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            query = "SELECT id, capacity, location FROM restaurant_tables WHERE 1=1"
            params = []
            
            if location:
                query += " AND location=?"
                params.append(location)
            if guests:
                query += " AND capacity>=?"
                params.append(guests)
            
            cursor.execute(query, params)
            tables = cursor.fetchall()

            slots_to_check = [time] if time else VALID_SLOTS
            availability = {}

            for slot in slots_to_check:
                cursor.execute("SELECT table_id FROM reservations WHERE date=? AND time=? AND status='confirmed'", 
                    (date, slot))
                
                reserved_ids = {row[0] for row in cursor.fetchall()}
                free_tables = [t for t in tables if t[0] not in reserved_ids]

                if free_tables:
                    availability[slot] = {
                        "available": True,
                        "free_table_count": len(free_tables),
                        "max_capacity": max(t[1] for t in free_tables),
                        "locations": list({t[2] for t in free_tables})
                    }
                else:
                    availability[slot] = {"available": False, "free_table_count": 0, "max_capacity": 0, "locations": []}

            return {"status": "success", "date": date, "availability": availability}
    except Exception as e:
        return {"status": "error", "message": f"Availability check failed: {str(e)}"}

def make_reservation(name: str, date: str, time: str, guests: int, location: str = None):
    name = name.lower()

    if location and location not in LOCATIONS:
        return {"status": "error", "message": f"Invalid location. Valid values: {', '.join(LOCATIONS)}"}

    if guests <= 0:
        return {"status": "error", "message": "Number of guests must be a positive integer."}

    if not is_future_datetime(date, time):
        return {"status": "error", "message": "Cannot book for a past date/time."}

    if time not in VALID_SLOTS:
        return {"status": "error", "message": f"Invalid slot. Use: {', '.join(VALID_SLOTS)}"}

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT table_id FROM reservations WHERE date=? AND time=? AND status='confirmed'", (date, time))
            
            reserved_ids = {row[0] for row in cursor.fetchall()}

            if location:
                cursor.execute(
                    """SELECT id, capacity, location, label FROM restaurant_tables
                    WHERE capacity >= ? AND location = ?
                    ORDER BY capacity ASC""",
                    (guests, location)
                )
            else:
                cursor.execute( 
                    """SELECT id, capacity, location, label FROM restaurant_tables
                    WHERE capacity >= ?
                    ORDER BY capacity ASC""",
                    (guests,)
                )
            
            suitable_tables = cursor.fetchall()

            available_table = next((t for t in suitable_tables if t[0] not in reserved_ids), None)
            if not available_table:
                return {"status": "error", "message": "No suitable table available for this criteria."}

            table_id, table_capacity, table_location, table_label = available_table

            cursor.execute("""INSERT INTO reservations (table_id, name, date, time, guests, status)
                VALUES (?, ?, ?, ?, ?, 'confirmed')""", 
                (table_id, name, date, time, guests))
            
            res_id = cursor.lastrowid
            conn.commit()
            
            return {
                "status": "success",
                "reservation_id": res_id,
                "details": {"name": name, "date": date, "time": time, "guests": guests, "table": table_label, "location": table_location}
            }
    except Exception as e:
        return {"status": "error", "message": f"Reservation failed: {str(e)}"}

def cancel_reservation(reservation_id: int, name: str):    
    name = name.lower()
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM reservations WHERE id=? AND name=?", (reservation_id, name))

            if not cursor.fetchone():
                return {"status": "error", "message": f"Reservation {reservation_id} not found for {name}."}

            cursor.execute("UPDATE reservations SET status='cancelled' WHERE id=? AND name=?", (reservation_id, name))

            conn.commit()
            return {"status": "success", "message": f"Reservation {reservation_id} has been cancelled for {name}."}
    except Exception as e:
        return {"status": "error", "message": f"Cancellation failed: {str(e)}"}
    
# ─── Tool Definitions ───────────────────────────────────────────────────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "view_menu",
            "description": "Get menu items optionally by category. Call before add_to_cart.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "enum": MENU_CATEGORIES}
                },
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_to_cart",
            "description": "Add item to cart. Use exact name from view_menu. size required for pizzas only.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "quantity": {"type": "integer", "default": 1},
                    "size": {"type": "string", "enum": PIZZA_SIZES}
                },
                "required": ["name", "quantity"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "view_cart",
            "description": "Show cart and total.",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "remove_from_cart",
            "description": "Remove a specific quantity of an item from the cart.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "size": {"type": "string", "enum": PIZZA_SIZES},
                    "quantity": {"type": "integer", "default": 1}
                },
                "required": ["name", "quantity"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "clear_cart",
            "description": "Empty cart. Only if customer explicitly asks.",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "confirm_order",
            "description": "Finalize order. Ask for name+time+date if missing.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "time": {"type": "string", "description": "HH:MM"},
                    "date": {"type": "string", "description": "YYYY-MM-DD"}
                },
                "required": ["name", "time", "date"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "view_availability",
            "description": "Check free tables. Always call before make_reservation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date":     {"type": "string", "description": "YYYY-MM-DD"},
                    "time":     {"type": "string", "description": f"HH:MM. Valid: {', '.join(VALID_SLOTS)}"},
                    "location": {"type": "string", "enum": LOCATIONS},
                    "guests":   {"type": "integer", "description": "Number of guests"}
                },
                "required": ["date"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "make_reservation",
            "description": "Book a table. Call view_availability first. Ask for any missing field.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "date": {"type": "string", "description": "YYYY-MM-DD"},
                    "time": {"type": "string", "description": f"HH:MM. Valid: {', '.join(VALID_SLOTS)}"},
                    "guests": {"type": "integer"},
                    "location": {"type": "string", "enum": LOCATIONS}
                },
                "required": ["name", "date", "time", "guests"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_reservation",
            "description": "Cancel reservation. Requires reservation_id + name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reservation_id": {"type": "integer"},
                    "name": {"type": "string"}
                },
                "required": ["reservation_id", "name"],
                "additionalProperties": False
            }
        }
    }
]

AVAILABLE_FUNCTIONS = {
    "view_menu": view_menu,
    "add_to_cart": add_to_cart,
    "view_cart": view_cart,
    "remove_from_cart": remove_from_cart,
    "clear_cart": clear_cart,
    "confirm_order": confirm_order,
    "view_availability": view_availability,
    "make_reservation": make_reservation,
    "cancel_reservation": cancel_reservation,
}

SESSION_AWARE_FUNCTIONS = {"view_cart", "add_to_cart", "remove_from_cart", "clear_cart", "confirm_order"}