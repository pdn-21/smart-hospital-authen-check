import streamlit as st
import pytz

# --- Configuration ---
API_BASE_URL = "http://127.0.0.1:8000/api"
THAI_TZ = pytz.timezone('Asia/Bangkok')

def init_session_state():
    if 'logs' not in st.session_state:
        st.session_state.logs = []
    if 'visit_data' not in st.session_state:
        st.session_state.visit_data = []
    if 'show_print_preview' not in st.session_state:
        st.session_state.show_print_preview = False
    if 'print_deps' not in st.session_state:
        st.session_state.print_deps = []