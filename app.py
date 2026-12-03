import json
import os
import random
import string

import streamlit as st

DB_FILE = "data.json"
MAX_DEPOSIT = 10000

st.set_page_config(page_title="Simple Bank", page_icon="🏦", layout="centered")


# ---------------------------------------------------------------- backend ---
class Bank:
    """Same logic as your console app, but methods return results
    instead of using input()/print(), so the UI can display them."""

    @staticmethod
    def load():
        try:
            with open(DB_FILE, "r", encoding="utf-8-sig") as fs:
                return json.loads(fs.read())
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    @staticmethod
    def save(data):
        with open(DB_FILE, "w", encoding="utf-8") as fs:
            fs.write(json.dumps(data, indent=2))

    @staticmethod
    def generate_account(existing):
        taken = {u["accountNo."] for u in existing}
        while True:
            chars = (
                random.choices(string.digits, k=3)
                + random.choices(string.ascii_letters, k=2)
                + random.choices("!@#$%^&*", k=1)
            )
            random.shuffle(chars)
            acc = "".join(chars)
            if acc not in taken:
                return acc

    @staticmethod
    def find(data, account_no, pin):
        for u in data:
            if u["accountNo."] == account_no and u["pin"] == pin:
                return u
        return None


def parse_pin(text):
    """Return int PIN if it is exactly 4 digits, else None."""
    text = text.strip()
    return int(text) if text.isdigit() and len(text) == 4 else None


def login_fields(key):
    c1, c2 = st.columns(2)
    acc = c1.text_input("Account number", key=f"acc_{key}").strip()
    pin = c2.text_input("PIN", type="password", max_chars=4, key=f"pin_{key}")
    return acc, pin


def get_user(data, acc, pin_text):
    pin = parse_pin(pin_text)
    if not acc or pin is None:
        st.error("Enter your account number and your 4-digit PIN.")
        return None
    user = Bank.find(data, acc, pin)
    if user is None:
        st.error("No account matches that account number and PIN.")
    return user


# ------------------------------------------------------------------ pages ---
def page_home():
    st.title("🏦 Simple Bank")
    st.write("A small demo banking app. Pick an action from the sidebar.")
    data = Bank.load()
    c1, c2 = st.columns(2)
    c1.metric("Accounts", len(data))
    c2.metric("Money held", f"₹{sum(u['balance'] for u in data):,}")
    st.info(
        "This is a demo. Please don't enter real phone numbers, emails or PINs."
    )


def page_create():
    st.header("Create account")
    with st.form("create"):
        name = st.text_input("Full name")
        c1, c2 = st.columns(2)
        age = c1.number_input("Age", min_value=1, max_value=120, value=18, step=1)
        phone = c2.text_input("Contact number")
        email = st.text_input("Email")
        pin_text = st.text_input("Choose a 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create account", type="primary")

    if not submitted:
        return
    pin = parse_pin(pin_text)
    if not name.strip():
        st.error("Enter your name.")
    elif age < 18:
        st.error("You must be 18 or older to open an account.")
    elif not phone.strip().isdigit():
        st.error("Contact number should contain digits only.")
    elif "@" not in email:
        st.error("Enter a valid email address.")
    elif pin is None:
        st.error("PIN must be exactly 4 digits.")
    else:
        data = Bank.load()
        info = {
            "name": name.strip(),
            "age": int(age),
            "Phone": int(phone),
            "email": email.strip(),
            "pin": pin,
            "accountNo.": Bank.generate_account(data),
            "balance": 0,
        }
        data.append(info)
        Bank.save(data)
        st.success("Account created.")
        st.warning(f"Save your account number: **{info['accountNo.']}**")
        st.balloons()


def page_deposit():
    st.header("Deposit money")
    with st.form("deposit"):
        acc, pin = login_fields("dep")
        amount = st.number_input(
            f"Amount (max ₹{MAX_DEPOSIT:,} per deposit)", min_value=0, step=100
        )
        go = st.form_submit_button("Deposit", type="primary")
    if go:
        data = Bank.load()
        user = get_user(data, acc, pin)
        if user is None:
            return
        if amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif amount > MAX_DEPOSIT:
            st.error(f"The most you can deposit at once is ₹{MAX_DEPOSIT:,}.")
        else:
            user["balance"] += int(amount)
            Bank.save(data)
            st.success(f"Deposited ₹{int(amount):,}. New balance: ₹{user['balance']:,}")


def page_withdraw():
    st.header("Withdraw money")
    with st.form("withdraw"):
        acc, pin = login_fields("wd")
        amount = st.number_input("Amount", min_value=0, step=100)
        go = st.form_submit_button("Withdraw", type="primary")
    if go:
        data = Bank.load()
        user = get_user(data, acc, pin)
        if user is None:
            return
        if amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif amount > user["balance"]:
            st.error(f"Insufficient balance. You have ₹{user['balance']:,}.")
        else:
            user["balance"] -= int(amount)
            Bank.save(data)
            st.success(f"Withdrew ₹{int(amount):,}. New balance: ₹{user['balance']:,}")


def page_details():
    st.header("Account details")
    with st.form("details"):
        acc, pin = login_fields("det")
        go = st.form_submit_button("Show details", type="primary")
    if go:
        user = get_user(Bank.load(), acc, pin)
        if user:
            st.metric("Balance", f"₹{user['balance']:,}")
            st.table(
                {
                    "Name": user["name"],
                    "Age": user["age"],
                    "Phone": user["Phone"],
                    "Email": user["email"],
                    "Account number": user["accountNo."],
                    "PIN": "••••",
                }.items()
            )


def page_update():
    st.header("Update details")
    st.caption("Leave a field empty to keep it as it is. Account number and balance can't be changed.")
    with st.form("update"):
        acc, pin = login_fields("upd")
        st.divider()
        name = st.text_input("New name")
        c1, c2 = st.columns(2)
        age = c1.text_input("New age")
        phone = c2.text_input("New contact number")
        email = st.text_input("New email")
        new_pin = st.text_input("New PIN (4 digits)", type="password", max_chars=4)
        go = st.form_submit_button("Save changes", type="primary")
    if not go:
        return

    data = Bank.load()
    user = get_user(data, acc, pin)
    if user is None:
        return

    changes = {}
    if name.strip():
        changes["name"] = name.strip()
    if age.strip():
        if not age.strip().isdigit() or int(age) < 18:
            return st.error("Age must be a number, 18 or above.")
        changes["age"] = int(age)
    if phone.strip():
        if not phone.strip().isdigit():
            return st.error("Contact number should contain digits only.")
        changes["Phone"] = int(phone)
    if email.strip():
        if "@" not in email:
            return st.error("Enter a valid email address.")
        changes["email"] = email.strip()
    if new_pin.strip():
        p = parse_pin(new_pin)
        if p is None:
            return st.error("PIN must be exactly 4 digits.")
        changes["pin"] = p

    if not changes:
        st.info("Nothing to update.")
    else:
        user.update(changes)
        Bank.save(data)
        st.success("Details updated.")


def page_delete():
    st.header("Delete account")
    with st.form("delete"):
        acc, pin = login_fields("del")
        sure = st.checkbox("I understand this permanently deletes my account")
        go = st.form_submit_button("Delete account", type="primary")
    if go:
        data = Bank.load()
        user = get_user(data, acc, pin)
        if user is None:
            return
        if not sure:
            st.warning("Tick the box to confirm deletion.")
        else:
            data.remove(user)
            Bank.save(data)
            st.success("Account deleted.")


# ------------------------------------------------------------------- main ---
PAGES = {
    "Home": page_home,
    "Create account": page_create,
    "Deposit": page_deposit,
    "Withdraw": page_withdraw,
    "Account details": page_details,
    "Update details": page_update,
    "Delete account": page_delete,
}

st.sidebar.title("Simple Bank")
choice = st.sidebar.radio("Menu", list(PAGES), label_visibility="collapsed")
PAGES[choice]()