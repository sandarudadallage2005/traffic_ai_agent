import streamlit as st
import random
import time

# --- USERNAME & PASSWORD ---
USERNAME = "sandaru"
PASSWORD = "1234"

# --- Streamlit page config ---
st.set_page_config(page_title="AI Traffic Control Dashboard", layout="centered")

# --- Session state for login ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# --- Login Page ---
if not st.session_state.logged_in:
    st.title("AI Traffic Control System Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if username == USERNAME and password == PASSWORD:
            st.session_state.logged_in = True
            st.success("Login successful! Welcome to the Traffic Dashboard.")
        else:
            st.error("Invalid username or password")

# --- Dashboard ---
if st.session_state.logged_in:
    st.title("Traffic Density Dashboard")

    # Containers for dynamic updates
    containers = {
        "North-South": st.empty(),
        "East-West": st.empty(),
        "North-East": st.empty(),
        "South-West": st.empty()
    }
    table_container = st.empty()

    while True:
        # Simulate traffic data
        traffic_data = {road: random.randint(0, 20) for road in containers.keys()}

        # Determine colors based on traffic
        def traffic_color(value):
            if value <= 7:
                return "green"
            elif value <= 14:
                return "yellow"
            else:
                return "red"

        # Display bars
        for road, container in containers.items():
            container.markdown(f"""
            **{road} Road:** {traffic_data[road]} vehicles  
            <div style='background-color:{traffic_color(traffic_data[road])}; height:30px; width:{traffic_data[road]*5}%; border-radius:5px;'></div>
            """, unsafe_allow_html=True)

        # Display numeric table
        table_container.table({
            "Direction": list(traffic_data.keys()),
            "Vehicles": list(traffic_data.values())
        })

        time.sleep(2)  # update every 2 seconds