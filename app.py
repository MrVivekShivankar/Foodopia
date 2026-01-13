import streamlit as st

# Page config for title and icon
st.set_page_config(page_title="Foodopia 🍽️", page_icon="🍽️", layout="centered")

# Initialize session state variables for navigation and order history
if 'page' not in st.session_state:
    st.session_state.page = 'menu'  # pages: menu, customer_details, payment, confirmation

if 'order_history' not in st.session_state:
    st.session_state.order_history = []

if 'current_order' not in st.session_state:
    st.session_state.current_order = {}

if 'customer_info' not in st.session_state:
    st.session_state.customer_info = {}

if 'payment_info' not in st.session_state:
    st.session_state.payment_info = {}

# Sample menu items with images (added more items as requested)
menu = {
    "Margherita Pizza": {"price": 250, "img": "https://i.imgur.com/6HcYk9q.jpg"},
    "Paneer Butter Masala": {"price": 180, "img": "https://i.imgur.com/VxFqB5k.jpg"},
    "Veg Biryani": {"price": 150, "img": "https://i.imgur.com/1DqP3A9.jpg"},
    "Chicken Biryani": {"price": 220, "img": "https://i.imgur.com/9kZkqXE.jpg"},
    "French Fries": {"price": 100, "img": "https://i.imgur.com/7EDXQp0.jpg"},
    "Cold Coffee": {"price": 90, "img": "https://i.imgur.com/tVJ6F9n.jpg"},
    # Additional items added below
    "Chocolate Brownie": {"price": 120, "img": "https://i.imgur.com/7xX7Jpz.jpg"},
    "Caesar Salad": {"price": 130, "img": "https://i.imgur.com/NbFqW1T.jpg"},
    "Garlic Bread": {"price": 80, "img": "https://i.imgur.com/5kF3QZk.jpg"},
    "Mango Lassi": {"price": 95, "img": "https://i.imgur.com/2Nk9qFI.jpg"},
}

def calculate_total(order):
    total = 0
    for item, qty in order.items():
        total += menu[item]['price'] * qty
    return total

def reset_order():
    st.session_state.current_order = {}
    st.session_state.customer_info = {}
    st.session_state.payment_info = {}
    st.session_state.page = 'menu'

# --- PAGE: MENU ---

def page_menu():
    st.markdown("<h1 style='text-align: center; color: darkgreen;'>Foodopia 🍽️</h1>", unsafe_allow_html=True)
    st.markdown("---")
    st.header("Menu")

    order = {}

    cols = st.columns(3)
    for i, (item, details) in enumerate(menu.items()):
        with cols[i % 3]:
            st.image(details['img'], width=150)
            st.markdown(f"**{item}**")
            st.markdown(f"Price: ₹{details['price']}")
            qty = st.number_input(f"Quantity", min_value=0, max_value=10, step=1, key=item)
            if qty > 0:
                order[item] = qty

    if order:
        st.subheader("Your Order Summary")
        order_data = {
            "Item": [],
            "Quantity": [],
            "Price (₹)": []
        }
        for item, qty in order.items():
            order_data["Item"].append(item)
            order_data["Quantity"].append(qty)
            order_data["Price (₹)"].append(menu[item]['price'] * qty)
        st.table(order_data)
        total_price = calculate_total(order)
        st.markdown(f"### Total: ₹{total_price}")

        if st.button("Proceed to Customer Details"):
            st.session_state.current_order = order
            st.session_state.page = 'customer_details'
            st.rerun()
    else:
        st.info("Please select items to order.")

    st.markdown("---")
    # Show previous orders if any
    if st.session_state.order_history:
        st.subheader("Order History (This session)")
        for idx, past_order in enumerate(st.session_state.order_history[::-1], 1):
            st.markdown(f"**Order #{len(st.session_state.order_history) - idx + 1}**")
            items = past_order['order']
            cust = past_order['customer_info']
            pay = past_order['payment_info']
            total = calculate_total(items)
            st.write(f"Customer: {cust.get('name', 'N/A')}")
            st.write(f"Items: {', '.join([f'{k} x{v}' for k,v in items.items()])}")
            st.write(f"Payment: {pay.get('method', 'N/A')}")
            st.write(f"Total Paid: ₹{total}")
            st.markdown("---")

# --- PAGE: CUSTOMER DETAILS ---

def page_customer_details():
    st.header("Customer Details")
    with st.form("customer_form"):
        name = st.text_input("Name", max_chars=50)
        phone = st.text_input("Phone Number", max_chars=15)
        address = st.text_area("Delivery Address", max_chars=200)
        submitted = st.form_submit_button("Proceed to Payment")

        if submitted:
            if not name.strip():
                st.error("Please enter your name.")
            elif not phone.strip() or not phone.strip().isdigit() or len(phone.strip()) < 7:
                st.error("Please enter a valid phone number (digits only).")
            elif not address.strip():
                st.error("Please enter your delivery address.")
            else:
                st.session_state.customer_info = {
                    "name": name.strip(),
                    "phone": phone.strip(),
                    "address": address.strip()
                }
                st.session_state.page = 'payment'
                st.rerun()

    if st.button("Back to Menu"):
        st.session_state.page = 'menu'
        st.rerun()

# --- PAGE: PAYMENT ---

def page_payment():
    st.header("Payment Options")

    payment_method = st.radio("Choose Payment Method:", ["UPI Payment", "Card Payment", "Cash On Delivery"])

    if payment_method == "UPI Payment":
        with st.form("upi_form"):
            upi_id = st.text_input("Enter UPI ID (Demo: yourname@upi)")
            submitted = st.form_submit_button("Verify & Pay")

            if submitted:
                if not upi_id.strip() or "@" not in upi_id:
                    st.error("Please enter a valid UPI ID.")
                else:
                    st.session_state.payment_info = {
                        "method": "UPI",
                        "details": upi_id.strip()
                    }
                    st.session_state.page = 'confirmation'
                    st.rerun()

    elif payment_method == "Card Payment":
        with st.form("card_form"):
            card_number = st.text_input("Card Number (16 digits)", max_chars=16)
            card_name = st.text_input("Name on Card")
            expiry = st.text_input("Expiry Date (MM/YY)", max_chars=5)
            cvv = st.text_input("CVV (3 digits)", max_chars=3, type="password")
            submitted = st.form_submit_button("Verify & Pay")

            if submitted:
                # Simple demo validation
                if len(card_number) != 16 or not card_number.isdigit():
                    st.error("Invalid card number. Must be 16 digits.")
                elif not card_name.strip():
                    st.error("Please enter name on card.")
                elif len(expiry) != 5 or expiry[2] != '/':
                    st.error("Expiry date must be in MM/YY format.")
                elif len(cvv) != 3 or not cvv.isdigit():
                    st.error("Invalid CVV.")
                else:
                    st.session_state.payment_info = {
                        "method": "Card",
                        "details": {
                            "card_number": card_number,
                            "card_name": card_name.strip(),
                            "expiry": expiry,
                        }
                    }
                    st.session_state.page = 'confirmation'
                    st.rerun()

    else:  # Cash On Delivery
        if st.button("Confirm Cash On Delivery"):
            st.session_state.payment_info = {
                "method": "Cash On Delivery"
            }
            st.session_state.page = 'confirmation'
            st.rerun()

    if st.button("Back to Customer Details"):
        st.session_state.page = 'customer_details'
        st.rerun()

# --- PAGE: CONFIRMATION ---

def page_confirmation():
    st.header("Order Confirmation")

    name = st.session_state.customer_info.get("name", "Customer")
    payment_method = st.session_state.payment_info.get("method", "N/A")

    # Intentional defect example (toggle comment to introduce defect):
    # Defect: Sometimes total price calculation misses one item price
    # Uncomment below to simulate defect:
    # total_price = sum(menu[item]['price'] for item in st.session_state.current_order)  # missing qty multiplication
    # Correct calculation:
    total_price = calculate_total(st.session_state.current_order)

    st.success(f"Thank you, {name}! Your order has been placed successfully.")

    st.markdown(f"**Order Details:**")
    for item, qty in st.session_state.current_order.items():
        st.write(f"{item} x {qty} = ₹{menu[item]['price']*qty}")

    st.markdown(f"**Total Paid:** ₹{total_price}")
    st.write(f"**Payment Method:** {payment_method}")

    if payment_method == "Cash On Delivery":
        st.info(f"Thank you {name}, your food will be delivered shortly and payment will be collected on delivery.")
    elif payment_method == "UPI":
        st.info(f"UPI Payment received successfully. Thank you {name}!")
    elif payment_method == "Card":
        st.info(f"Card payment processed successfully. Thank you {name}!")

    if st.button("Place New Order"):
        # Save order to history
        st.session_state.order_history.append({
            "order": st.session_state.current_order,
            "customer_info": st.session_state.customer_info,
            "payment_info": st.session_state.payment_info
        })
        reset_order()
        st.rerun()

    if st.button("Exit"):
        st.stop()

# --- MAIN APP LOGIC ---

def main():
    if st.session_state.page == 'menu':
        page_menu()
    elif st.session_state.page == 'customer_details':
        page_customer_details()
    elif st.session_state.page == 'payment':
        page_payment()
    elif st.session_state.page == 'confirmation':
        page_confirmation()
    else:
        st.error("Unknown page. Resetting app...")
        reset_order()
        st.rerun()


if __name__ == "__main__":
    main()
