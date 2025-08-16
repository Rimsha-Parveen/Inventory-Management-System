import streamlit as st
import sqlite3
import pandas as pd

conn = sqlite3.connect("inventory.db")
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS products
             (id INTEGER PRIMARY KEY AUTOINCREMENT,
              name TEXT,
              quantity INTEGER,
              price REAL)''')
conn.commit()

st.title("📦 Inventory Management System")

menu = ["Add Product", "View Inventory", "Stock In", "Stock Out", "Low Stock Alert", "Reports"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Product":
    name = st.text_input("Product Name")
    quantity = st.number_input("Quantity", min_value=0, step=1)
    price = st.number_input("Price", min_value=0.0, step=0.1)
    if st.button("Add"):
        c.execute("INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)", (name, quantity, price))
        conn.commit()
        st.success("Product Added")

elif choice == "View Inventory":
    df = pd.read_sql("SELECT * FROM products", conn)
    st.dataframe(df)

elif choice == "Stock In":
    products = pd.read_sql("SELECT id, name FROM products", conn)
    product = st.selectbox("Select Product", products["name"].tolist())
    qty = st.number_input("Quantity to Add", min_value=1, step=1)
    if st.button("Update Stock In"):
        pid = products[products["name"] == product]["id"].values[0]
        c.execute("UPDATE products SET quantity = quantity + ? WHERE id=?", (qty, pid))
        conn.commit()
        st.success("Stock Updated")

elif choice == "Stock Out":
    products = pd.read_sql("SELECT id, name, quantity FROM products", conn)
    product = st.selectbox("Select Product", products["name"].tolist())
    qty = st.number_input("Quantity to Remove", min_value=1, step=1)
    if st.button("Update Stock Out"):
        pid = products[products["name"] == product]["id"].values[0]
        available = products[products["name"] == product]["quantity"].values[0]
        if qty <= available:
            c.execute("UPDATE products SET quantity = quantity - ? WHERE id=?", (qty, pid))
            conn.commit()
            st.success("Stock Updated")
        else:
            st.error("Not enough stock")

elif choice == "Low Stock Alert":
    threshold = st.number_input("Low Stock Threshold", min_value=1, value=5)
    df = pd.read_sql("SELECT * FROM products WHERE quantity <= ?", conn, params=(threshold,))
    st.dataframe(df)

elif choice == "Reports":
    df = pd.read_sql("SELECT name, quantity, price, (quantity*price) as total_value FROM products", conn)
    st.subheader("Inventory Report")
    st.dataframe(df)
    st.metric("Total Inventory Value", df["total_value"].sum())
