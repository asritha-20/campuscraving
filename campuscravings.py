import random
from datetime import datetime

import streamlit as st

st.set_page_config(page_title="Campus Cravings", page_icon="🍔", layout="wide")

GST_RATE = 0.05

# category -> list of (name, price, emoji, description, is_veg)
MENU = {
    "🥪 Snacks": [
        ("Veg Puff", 20, "🥟", "Crispy puff with spicy veg filling", True),
        ("Samosa (2 pcs)", 25, "🔺", "Hot potato samosa with chutney", True),
        ("Veg Sandwich", 45, "🥪", "Grilled sandwich with fresh veggies", True),
        ("Chicken Puff", 30, "🥐", "Flaky puff with chicken masala", False),
        ("French Fries", 60, "🍟", "Salted and crunchy", True),
    ],
    "🍛 Meals": [
        ("Veg Meals", 80, "🍱", "Rice, sambar, dal, curry, curd", True),
        ("Veg Biryani", 90, "🍛", "Served with raita", True),
        ("Chicken Biryani", 130, "🍗", "Dum biryani with raita and salan", False),
        ("Curd Rice", 50, "🍚", "Cool and tempered", True),
        ("Egg Fried Rice", 85, "🍳", "Wok tossed with egg", False),
    ],
    "🍜 Fast Food": [
        ("Veg Noodles", 70, "🍜", "Indo-Chinese style", True),
        ("Veg Manchurian", 75, "🥡", "Tangy and spicy", True),
        ("Veg Burger", 65, "🍔", "Crispy patty with mayo", True),
        ("Chicken Pizza", 150, "🍕", "Cheesy 7 inch pizza", False),
    ],
    "🥤 Drinks": [
        ("Tea", 10, "🍵", "Strong masala chai", True),
        ("Filter Coffee", 15, "☕", "Fresh and aromatic", True),
        ("Lemon Soda", 30, "🍋", "Sweet or salt", True),
        ("Mango Shake", 60, "🥭", "Thick and chilled", True),
    ],
    "🍨 Desserts": [
        ("Gulab Jamun (2 pcs)", 30, "🍮", "Warm and soft", True),
        ("Ice Cream", 40, "🍨", "Vanilla scoop", True),
        ("Chocolate Brownie", 55, "🍫", "Rich and fudgy", True),
    ],
}

# name -> (price, emoji)
ITEMS = {n: (p, e) for items in MENU.values() for n, p, e, _, _ in items}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;800&family=Nunito:wght@400;600;700&display=swap');
.stApp { background:#F6FAFF; color:#1F2A44; font-family:'Nunito',sans-serif; }
[data-testid="stHeader"] { background:transparent; }
[data-testid="stSidebar"] { background:#FFFFFF; border-right:1px solid #DCE7F7; }
.stApp h1,.stApp h2,.stApp h3 { font-family:'Baloo 2',sans-serif; color:#1F2A44; }
.stApp p, .stApp label, .stApp li, [data-testid="stSidebar"] * { color:#1F2A44; }
.hero { background:#FFD84D; border-radius:24px; padding:26px 30px; margin-bottom:18px; }
.hero .title { font:800 2.6rem 'Baloo 2',sans-serif; line-height:1.1; }
.food { text-align:center; min-height:170px; }
.food .icon { font-size:3.2rem; }
.food .name { font:600 1.15rem 'Baloo 2',sans-serif; }
.food .desc { font-size:.85rem; color:#5B6785; }
.food .price { font-weight:700; color:#D9365E; font-size:1.1rem; }
[data-testid="stVerticalBlockBorderWrapper"] { background:#FFFFFF; border-radius:18px; }
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
  background:#FFFFFF; border:1.5px solid #2F6BFF; border-radius:12px; font-weight:700; }
.stButton button p, .stDownloadButton button p, .stFormSubmitButton button p { color:#2F6BFF; }
.stButton button:hover, .stDownloadButton button:hover, .stFormSubmitButton button:hover {
  background:#EAF1FF; border-color:#2F6BFF; }
.stTextInput input, [data-baseweb="select"] > div { background:#FFFFFF; color:#1F2A44; }
</style>
""", unsafe_allow_html=True)

# ---------- State ----------
for key, value in {"cart": {}, "page": "menu", "customer": {}, "order": None}.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------- Actions (callbacks) ----------
def change_qty(name, delta):
    cart = st.session_state.cart
    qty = min(cart.get(name, 0) + delta, 20)
    if qty <= 0:
        cart.pop(name, None)
    else:
        cart[name] = qty


def add_item(name):
    change_qty(name, 1)
    st.toast(f"{name} added to cart", icon="✅")


def remove_item(name):
    st.session_state.cart.pop(name, None)


def go(page):
    st.session_state.page = page


def clear_cart():
    st.session_state.cart = {}
    go("menu")


def place_order():
    subtotal, gst, total = totals()
    st.session_state.order = {
        "id": f"CC{random.randint(1000, 9999)}",
        "time": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
        "items": dict(st.session_state.cart),
        "customer": dict(st.session_state.customer),
        "subtotal": subtotal,
        "gst": gst,
        "total": total,
    }
    st.session_state.cart = {}
    go("done")


# ---------- Helpers ----------
def totals():
    subtotal = sum(ITEMS[n][0] * q for n, q in st.session_state.cart.items())
    gst = round(subtotal * GST_RATE, 2)
    return subtotal, gst, round(subtotal + gst, 2)


def bill_rows(items):
    rows = "| Item | Qty | Price | Amount |\n|---|---:|---:|---:|\n"
    for n, q in items.items():
        price = ITEMS[n][0]
        rows += f"| {n} | {q} | ₹{price} | ₹{price * q} |\n"
    return rows


def bill_text(order):
    c = order["customer"]
    lines = [
        "CAMPUS CRAVINGS - BILL",
        f"Order ID : {order['id']}",
        f"Date     : {order['time']}",
        f"Name     : {c['name']} ({c['phone']})",
        f"Pickup   : {c['pickup']}",
        f"Payment  : {c['payment']}",
        "-" * 40,
    ]
    for n, q in order["items"].items():
        lines.append(f"{n:<24}x{q:<4}₹{ITEMS[n][0] * q}")
    lines += [
        "-" * 40,
        f"Subtotal : ₹{order['subtotal']:.2f}",
        f"GST 5%   : ₹{order['gst']:.2f}",
        f"TOTAL    : ₹{order['total']:.2f}",
    ]
    return "\n".join(lines)


# ---------- Pages ----------
def menu_page():
    col1, col2 = st.columns([3, 1])
    search = col1.text_input("Search food", placeholder="Biryani, tea, puff...")
    veg_only = col2.toggle("Veg only")

    for tab, (category, items) in zip(st.tabs(list(MENU)), MENU.items()):
        with tab:
            shown = [
                item for item in items
                if search.strip().lower() in item[0].lower() and (item[4] or not veg_only)
            ]
            if not shown:
                st.info("No items here. Try another category or change the search.")
                continue
            cols = st.columns(3)
            for i, (name, price, emoji, desc, veg) in enumerate(shown):
                with cols[i % 3].container(border=True):
                    st.markdown(
                        f"<div class='food'><div class='icon'>{emoji}</div>"
                        f"<div class='name'>{'🟢' if veg else '🔴'} {name}</div>"
                        f"<div class='desc'>{desc}</div>"
                        f"<div class='price'>₹{price}</div></div>",
                        unsafe_allow_html=True,
                    )
                    qty = st.session_state.cart.get(name, 0)
                    label = f"Add to cart ({qty} in cart)" if qty else "Add to cart"
                    st.button(label, key=f"add_{name}", on_click=add_item,
                              args=(name,))


def cart_page():
    st.subheader("🛒 Your cart")
    if not st.session_state.cart:
        st.info("Your cart is empty. Add something tasty from the menu.")
        return

    for name, qty in list(st.session_state.cart.items()):
        price, emoji = ITEMS[name]
        with st.container(border=True):
            c1, c2, c3, c4, c5, c6 = st.columns([4, 1, 1, 1, 2, 1])
            c1.markdown(f"**{emoji} {name}**  \n₹{price} each")
            c2.button("➖", key=f"minus_{name}", on_click=change_qty, args=(name, -1))
            c3.markdown(f"### {qty}")
            c4.button("➕", key=f"plus_{name}", on_click=change_qty, args=(name, 1))
            c5.markdown(f"**₹{price * qty}**")
            c6.button("🗑️", key=f"del_{name}", on_click=remove_item, args=(name,))

    subtotal, gst, total = totals()
    st.markdown(f"Subtotal: ₹{subtotal}  \nGST (5%): ₹{gst:.2f}")
    st.subheader(f"Total: ₹{total:.2f}")

    st.subheader("Your details")
    saved = st.session_state.customer
    with st.form("details"):
        name = st.text_input("Name", value=saved.get("name", ""))
        phone = st.text_input("Mobile number", value=saved.get("phone", ""), max_chars=10)
        pickup = st.selectbox("Pickup point", ["Main Canteen", "Library Block", "Boys Hostel", "Girls Hostel"])
        payment = st.radio("Payment", ["Cash at pickup", "UPI at pickup"], horizontal=True)
        submitted = st.form_submit_button("Generate bill")

    if submitted:
        phone = phone.strip()
        if not name.strip():
            st.error("Enter your name.")
        elif not (len(phone) == 10 and phone.isascii() and phone.isdigit()):
            st.error("Enter a 10 digit mobile number.")
        else:
            st.session_state.customer = {
                "name": name.strip(), "phone": phone,
                "pickup": pickup, "payment": payment,
            }
            go("confirm")
            st.rerun()

    st.button("Clear cart", on_click=clear_cart)


def confirm_page():
    if not st.session_state.cart or not st.session_state.customer:
        st.info("Add items and fill your details in the cart first.")
        st.button("Go to menu", on_click=go, args=("menu",))
        return
    c = st.session_state.customer
    subtotal, gst, total = totals()
    with st.container(border=True):
        st.subheader("🧾 Check your bill")
        st.text(f"{c['name']} | {c['phone']} | {c['pickup']} | {c['payment']}")
        st.markdown(bill_rows(st.session_state.cart))
        st.markdown(f"Subtotal: ₹{subtotal}  \nGST (5%): ₹{gst:.2f}")
        st.subheader(f"To pay: ₹{total:.2f}")
    col1, col2 = st.columns(2)
    col1.button("Edit cart", on_click=go, args=("cart",))
    col2.button("Confirm order", on_click=place_order)


def done_page():
    order = st.session_state.order
    if not order:
        st.info("No order yet.")
        st.button("Go to menu", on_click=go, args=("menu",))
        return
    st.success(f"Order placed! Your order ID is {order['id']}. Ready in about 20 minutes.")
    with st.container(border=True):
        st.markdown(bill_rows(order["items"]))
        st.subheader(f"Total: ₹{order['total']:.2f}")
    st.download_button("Download bill", bill_text(order), file_name=f"{order['id']}_bill.txt")
    st.button("Order more", on_click=go, args=("menu",))


# ---------- Layout ----------
with st.sidebar:
    st.header("🍔 Campus Cravings")
    st.button("Menu", on_click=go, args=("menu",))
    count = sum(st.session_state.cart.values())
    st.button(f"Cart ({count})", on_click=go, args=("cart",))
    st.metric("Cart total (with GST)", f"₹{totals()[2]:.2f}")

st.markdown(
    "<div class='hero'><div class='title'>Campus Cravings 😋</div>"
    "Class break lo aakali? Order now, pick up on campus.</div>",
    unsafe_allow_html=True,
)

if st.session_state.page != "done":
    n1, n2 = st.columns(2)
    n1.button("🍽️ Menu", key="top_menu", on_click=go, args=("menu",))
    n2.button(f"🛒 Cart ({count})", key="top_cart", on_click=go, args=("cart",))

{"menu": menu_page, "cart": cart_page, "confirm": confirm_page, "done": done_page}[st.session_state.page]()