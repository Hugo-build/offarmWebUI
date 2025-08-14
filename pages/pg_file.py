import streamlit as st
import os
import json


st.title("File Management 📂")
path = st.session_state.workspace_path

# Find all the files in the workspace
files = os.listdir(path)
#st.write("All files in the workspace:", files)

file4analysis = {
    "env": "env.json",
    "lineType": "lineType.json",
    "lineSys": "lineSys.json",
    "vessels": "vessels.json",
    "simu": "simu.json",
    "varSys": "varSys.json",
    "cases": "cases.json"
}

# Filter only JSON files in the workspace
json_files = [f for f in files if f.endswith('.json')]

# Let user select a file for each key
col1, col2 = st.columns(2)
with col1:
    selected_files = {}
    for key, default in file4analysis.items():
        selected_files[key] = st.selectbox(
        f"Select file for {key}", 
        options=json_files, 
        index=json_files.index(default) if default in json_files else 0
    )

st.write("Selected files for analysis:", selected_files)

def save_files():
    # Create a dictionary to store the file mappings
    file_mapping = {
        "workspace_path": path,
        "files": selected_files
    }
    
    # Save to a configuration file
    config_path = os.path.join(path, "input_config.json")
    with open(config_path, 'w') as f:
        json.dump(file_mapping, f, indent=4)
    st.success(f"File configuration saved to {config_path}")
    
    

# Fix the typo in the button callback
if st.button("Save Input File Dictionary"):
    save_files()
 



