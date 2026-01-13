import streamlit as st
import re

# Foodopia 🍽️ app with intentional defects for RCA testing

menu = {
    "Pizza": {"price": 250, "image": "https://via.placeholder.com/150?text=Pizza"},
    "Burger": {"price": 150, "image": "https://via.placeholder.com/150?text=Burger"},
    "Pasta": {"price": 200, "image": "https://via.placeholder.com/150?text=Pasta"},
    "Chocolate Brownie": {"price": 120, "image": "https://via.placeholder.com/150?text=Brownie"},
    "Caesar Salad": {"price": 180, "image": "https://via.placeholder.com/150?text=Salad"},
}

# Initialize session state variables
if "page" not in st.session_state:
    st.session_state.page = "menu"
if "current_order" not in st.session_state:
    st.session_state.current_order = {}
if "customer_info" not in st.session_state:
    st.session_state.customer_info = {}
if "payment_info" not in st.session_state:
    st.session_state.payment_info = {}
if "order_history" not in st.session_state:
    st.session_state.order_history = []

def reset_order():
    st.session_state.current_order = {}
    # === Intentional Defect D8: Do NOT reset customer_info to simulate residual data ===
    # st.session_state.customer_info = {}
    st.session_state.payment_info = {}
    st.session_state.page = "menu"

def is_valid_name(name):
    # Only letters (uppercase/lowercase) and spaces allowed
    return bool(re.fullmatch(r"[A-Za-z ]+", name.strip()))

def is_valid_phone(phone):
    # Only digits allowed, min length 7
    return phone.isdigit() and len(phone) >= 7

def page_menu():
    st.title("Foodopia 🍽️ - Menu")
    st.write("Select your items and quantities:")

    # Display menu items with quantity input
    for item, details in menu.items():
        cols = st.columns([1, 2, 1])
        with cols[0]:
            st.image(details["image"], width=80)
        with cols[1]:
            st.subheader(item)
            # === Intentional Defect D5: Show price + 10 instead of actual price ===
            st.markdown(f"Price: ₹{details['price'] + 10}")
        with cols[2]:
            # === Intentional Defect D7: Allow negative quantities (min_value=-5) ===
            qty = st.number_input(f"Quantity for {item}", min_value=-5, max_value=10, step=1, key=f"qty_{item}")
            st.session_state.current_order[item] = qty

    # Show ONE warning if any item has negative quantity
    negative_items = [item for item, qty in st.session_state.current_order.items() if qty < 0]
    if negative_items:
        st.warning(f"Negative quantity selected for item(s): {', '.join(negative_items)}")

    # Filter order to only positive quantities
    selected_items = {item: qty for item, qty in st.session_state.current_order.items() if qty > 0}

    if not selected_items:
        st.info("Please select items to order.")
        if st.button("Proceed to Customer Details"):
            st.warning("Cannot proceed without selecting items.")
    else:
        if st.button("Proceed to Customer Details"):
            st.session_state.current_order = selected_items  # Save filtered order
            st.session_state.page = "customer_details"
            st.experimental_rerun()

    # Show order history
    st.markdown("---")
    st.subheader("Order History")
    if not st.session_state.order_history:
        st.write("No past orders.")
    else:
        for idx, order in enumerate(st.session_state.order_history):
            st.markdown(f"**Order #{idx + 1}:**")
            cust = order["customer_info"]
            st.write(f"Name: {cust.get('name', 'N/A')}")
            st.write("Items:")
            for item, qty in order["order"].items():
                st.write(f"- {item}: {qty}")
            st.write(f"Payment Method: {order['payment_info'].get('method', 'N/A')}")
            st.write("")

def page_customer_details():
    st.title("Foodopia 🍽️ - Customer Details")

    name = st.text_input("Name", value=st.session_state.customer_info.get("name", ""))
    phone = st.text_input("Phone Number", value=st.session_state.customer_info.get("phone", ""))
    address = st.text_area("Delivery Address", value=st.session_state.customer_info.get("address", ""))

    if st.button("Submit Customer Details"):
        if not name:
            st.error("Please enter your name.")
        elif not is_valid_name(name):
            st.error("Name should only contain letters and spaces.")
        elif not phone:
            st.error("Please enter your phone number.")
        elif not is_valid_phone(phone):
            st.error("Phone number must contain digits only and be at least 7 digits.")
        elif not address:
            st.error("Please enter your delivery address.")
        else:
            # === Intentional Defect D2: Do NOT strip name input (leave trailing spaces) ===
            st.session_state.customer_info = {
                "name": name,  # no .strip()
                "phone": phone.strip(),
                "address": address.strip(),
            }
            st.session_state.page = "payment"
            st.experimental_rerun()

def page_payment():
    st.title("Foodopia 🍽️ - Payment")

    payment_methods = ["UPI Payment", "Card Payment", "Cash On Delivery"]
    payment_method = st.radio("Select Payment Method", payment_methods)

    if payment_method == "UPI Payment":
        upi_id = st.text_input("Enter your UPI ID (e.g., user@upi)")
        if st.button("Pay with UPI"):
            if not upi_id.strip() or "@" not in upi_id:
                st.error("Please enter a valid UPI ID.")
            else:
                # === Intentional Defect D3: Forgot to save payment_info in session_state ===
                # st.session_state.payment_info = {
                #     "method": "UPI",
                #     "details": upi_id.strip()
                # }
                st.session_state.page = "confirmation"
                st.experimental_rerun()

    elif payment_method == "Card Payment":
        card_number = st.text_input("Card Number (16 digits)")
        card_name = st.text_input("Cardholder Name")
        expiry = st.text_input("Expiry Date (MM/YY)")
        cvv = st.text_input("CVV (3 digits)")
        if st.button("Pay with Card"):
            if not card_number.isdigit() or len(card_number) != 16:
                st.error("Invalid card number. Must be 16 digits.")
            else:
                month, slash, year = expiry.partition('/')
                if len(expiry) != 5 or slash != '/' or not month.isdigit() or not year.isdigit():
                    st.error("Expiry date must be in MM/YY format.")
                elif int(month) < 0 or int(month) > 12:
                    # === Intentional Defect D4: Allow invalid expiry months ===
                    st.warning("Warning: Month seems invalid but accepted.")
                    st.session_state.payment_info = {
                        "method": "Card",
                        "details": {
                            "card_number": card_number,
                            "card_name": card_name,
                            "expiry": expiry,
                            "cvv": cvv,
                        },
                    }
                    st.session_state.page = "confirmation"
                    st.experimental_rerun()
                else:
                    st.session_state.payment_info = {
                        "method": "Card",
                        "details": {
                            "card_number": card_number,
                            "card_name": card_name,
                            "expiry": expiry,
                            "cvv": cvv,
                        },
                    }
                    st.session_state.page = "confirmation"
                    st.experimental_rerun()

    else:  # Cash On Delivery
        if st.button("Confirm Cash On Delivery"):
            st.session_state.payment_info = {
                "method": "Cash On Delivery",
                "details": None,
            }
            st.session_state.page = "confirmation"
            st.experimental_rerun()

def page_confirmation():
    st.title("Foodopia 🍽️ - Order Confirmation")

    st.subheader("Customer Details")
    cust = st.session_state.customer_info
    st.write(f"Name: {cust.get('name', '')}")
    st.write(f"Phone: {cust.get('phone', '')}")
    st.write(f"Address: {cust.get('address', '')}")

    st.subheader("Order Summary")
    order = st.session_state.current_order

    # === Intentional Defect D1: Incorrect total price calc (missing qty multiplication) ===
    # Uncomment below to activate defect:
    # total_price = sum(menu[item]['price'] for item in order)
    # Correct calculation:
    total_price = sum(menu[item]['price'] * qty for item, qty in order.items())

    for item, qty in order.items():
        price = menu[item]['price']
        st.write(f"{item} x {qty} = ₹{price * qty}")

    st.write(f"**Total Price: ₹{total_price}**")

    st.subheader("Payment Method")
    payment = st.session_state.payment_info
    st.write(payment.get("method", "Not specified"))

    if st.button("Place New Order"):
        # === Intentional Defect D6: Append last order twice (duplicate) ===
        if st.session_state.order_history:
            st.session_state.order_history.append(st.session_state.order_history[-1])
        st.session_state.order_history.append({
            "order": st.session_state.current_order,
            "customer_info": st.session_state.customer_info,
            "payment_info": st.session_state.payment_info,
        })
        reset_order()
        st.experimental_rerun()

    # === Intentional Defect D9: Back to menu without clearing order ===
    if st.button("Back to Menu (Keep current order)"):
        st.session_state.page = "menu"
        # Does NOT clear order or customer info
        st.experimental_rerun()

def main():
    if st.session_state.page == "menu":
        page_menu()
    elif st.session_state.page == "customer_details":
        page_customer_details()
    elif st.session_state.page == "payment":
        page_payment()
    elif st.session_state.page == "confirmation":
        page_confirmation()

if __name__ == "__main__":
    main()
