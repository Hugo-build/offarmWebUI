

import streamlit as st
import json
import pandas as pd
from utils.helpers import *





st.write(" The OFFstream app is a tool for managing variables & data for the OFFshore project.")
st.write("""
Welcome to the Ocean Engineering Tool. This application allows you to:
1. Create and manage variables
2. Create JSON configurations for wave and current models
3. Sample variable values and apply them to your configurations
""")
# with st.popover("App Settings", use_container_width=True):
#     st.markdown("Hello World 👋")
    
    
st.text("\n\n\n\n")
st.markdown("---")
st.markdown("multi-variable work flow:")
st.image("static/images/Home_workFlow.png")

    

