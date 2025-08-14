import streamlit as st
import json
import os

st.title("Setting ⚙️")

if os.path.exists("defaults.json"): 
    with open("defaults.json", "r") as f:
        defaults = json.load(f)
else:
    defaults = {}

st.divider()
# ------------------------------------------------------------------------------------------------
st.header("Workspace Configuration")

workspace_path = st.text_input(
    "Enter workspace path",
    value=st.session_state.workspace_path if st.session_state.workspace_path else "",
    placeholder="/path/to/your/workspace"
    )


# Workspace input
col1, col2 = st.columns([1, 1])
with col1:  
    # Set the current workspace
    if st.button("Set Workspace"):
        if os.path.exists(workspace_path):
            st.session_state.workspace_path = workspace_path
            st.success(f"Workspace set to: {workspace_path}")
        else:
            st.error("Invalid workspace path. Please enter a valid directory path.")

with col2:
    # Set the current workspace as default --> defaults.json
    if st.button("Set as default"):
        defaults["workspace_path"] = st.session_state.workspace_path
        with open("defaults.json", "w") as f:
            json.dump(defaults, f)
        st.success("Workspace set as default")


# -------------------------------------------------------------
st.header("Geometry file")

st.session_state.geometry_file = st.text_input(
    "Enter geometry file path",
    value=defaults["geometryFile_default"] if "geometryFile_default" in defaults else "",
    placeholder="/path/to/your/geometry/file"
    )

if st.button("Set as default", key="set_geometry_file_default"):
    defaults["geometry_file"] = st.session_state.geometry_file
    with open("defaults.json", "w") as f:
        json.dump(defaults, f)
    st.success("Geometry file set as default")







