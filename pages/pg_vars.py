import streamlit as st
import os
import json
import copy

st.title("🔧 Variable Configuration Manager")

# Get workspace path
path = st.session_state.workspace_path

# Load variable system information
def load_var_sys():
    """Load the variable system configuration"""
    try:
        var_sys_files = [f for f in os.listdir(path) if f.startswith('varSys') and f.endswith('.json')]
        if var_sys_files:
            with open(os.path.join(path, var_sys_files[0]), 'r') as f:
                return json.load(f)
    except:
        pass
    
    # Default variable system if not found
    return {
        "vars": ["var1", "var2", "var3", "var4", "var5"],
        "varNames": ["HS", "TP", "UC", "dirWave", "dirCur"],
        "varUnits": ["m", "s", "m/s", "deg", "deg"],
        "varDescription": [
            "Significant wave height", 
            "Peak wave period", 
            "Current velocity",
            "Wave propagation direction",
            "Current direction"
        ]
    }

# Get available config files
config_files = [f for f in os.listdir(path) if f.endswith('.json')]
var_sys = load_var_sys()

st.header("Configuration Files")
selected_file = st.selectbox("Select Config File", config_files)


        
       