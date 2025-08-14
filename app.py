import streamlit as st
import os
import json


# Custom CSS for title
st.markdown("""
    <style>
    .title {
        font-size: 54px !important;
        font-weight: bold;
        color: #0066cc;
        text-align: center;
        margin-bottom: 26px;
        font-family: 'Roboto', sans-serif;
        background: linear-gradient(to right, #0066cc, #4db8ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    </style>
    """, unsafe_allow_html=True)

# Display title once (removed duplicate)
st.markdown('<p class="title">OFFstream</p>', unsafe_allow_html=True)

# Log in popup
# if "logged_in" not in st.session_state:
#     st.session_state.logged_in = False

# if not st.session_state.logged_in:
#     st.title("Log in")
#     username = st.text_input("Username")
    

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Load settings
if os.path.exists("defaults.json"):
    with open("defaults.json", "r") as f:
        defaults = json.load(f)
else:
    defaults = {}



if "workspace_path" not in st.session_state:
    # If there is no default workspace path in the settings, use the default path usr0.
    st.session_state.workspace_path = defaults.get("workspace_path", "usr0")
    
    # If the default workspace path is not found, create a new one
    if st.session_state.workspace_path == "usr0":
        st.warning("⚠️ This is a temporary workspace path. It will be replaced with a more permanent path in the future.")
    if not os.path.exists(st.session_state.workspace_path):
        os.makedirs(st.session_state.workspace_path)

# Add this right after the title/CSS and before building pages

with st.sidebar.expander("Menu control", expanded=False):
    view = st.segmented_control(
        "",
        options=["All", "Home", "Model", "Simulate", "Data", "Visualize", "Settings"],
        default="Home"
    )
st.markdown("---")
# Define base pages with shorter titles
base_pages = {
    "OVERVIEW::": [
        st.Page("pages/page_home.py", title="Home", icon="🏠"),
    ],
    "MODEL::": [
        st.Page("pages/page_vessel.py", title="Vessel", icon="🚢"),
        st.Page("pages/page_env.py", title="Env", icon="🌊"),
        st.Page("pages/page_lineType.py", title="Line Types", icon="📏"),
        st.Page("pages/page_lineSys.py", title="Lines", icon="🪢"),
    ],
    "SIMULATE::": [
        st.Page("pages/pg_simu.py", title="Sim", icon="🚀"),
        st.Page("pages/page_runner.py", title="Run", icon="🏃"),
    ],
    "DATA::": [
        st.Page("pages/pg_file.py", title="Files", icon="📂"),
        st.Page("pages/pg_vars.py", title="Vars", icon="🔧"),
        st.Page("pages/page_sampler.py", title="Sample", icon="📊"),
    ],
    "VIS::": [
        st.Page("pages/pg_viz.py", title="Viz", icon="🗺️"),
    ],
    "SETTINGS::": [
        st.Page("pages/page_setting.py", title="Settings", icon="⚙️"),
        st.Page("pages/pg_resource.py", title="Resources", icon="📦"),
    ],
}

# Allowed page titles per view
allow = {
    "All": None,
    "Home": {"Home"},
    "Model": {"Vessel", "Env", "Line Types", "Lines"},
    "Simulate": {"Sim", "Run"},
    "Data": {"Files", "Vars", "Sample"},
    "Visualize": {"Viz"},
    "Settings": {"Settings", "Resources"},
}

def filter_nav(pages, selected_view):
    if allow[selected_view] is None:
        return pages
    filtered = {}
    for section, items in pages.items():
        keep = [p for p in items if p.title in allow[selected_view]]
        if keep:
            filtered[section] = keep
    return filtered

pg = st.navigation(filter_nav(base_pages, view))
pg.run()
# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++




