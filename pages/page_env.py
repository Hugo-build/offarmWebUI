import streamlit as st
import os
import json
import numpy as np
from utils.helpers import *


print("-----------------------------------")
print("current page: environment configs")

st.title("Environment 🌐")
st.write("This page is used to configure the environment for the simulation.")
st.write("You can configure the environment by selecting the environment type and then entering the required parameters.")

st.markdown("---")


# --------------------------------!
# Implemented
#  [] Add a simple visualization
#  [] Add instructions
# --------------------------------!

path = st.session_state.workspace_path

st.header("Irregular Wave 🌊")
st.warning("⚠️ Remember to save the config at the end")
if os.path.exists(path + "/env.json"):
    with open(path + "/env.json", "r") as f:
        env = json.load(f)
else:
    env = {
        "wave": {},
        "current": {}
    }
    with open(path + "/env.json", "w") as f:
        json.dump(env, f, indent=4)

st.session_state.env = env
if not os.path.exists(path + "/env.json"):
    with open(path + "/env.json", "w") as f:
        json.dump(env, f, indent=4)


irgWave = create_irgWave();

st.session_state.varSys = read_varSys(path)

# Define the spectrum type    
specType = st.selectbox("Select the spectrum type", ["Jonswap", "Pierson-Moskowitz", "Bretschneider"])
irgWave["specType"] = specType

if specType == "Jonswap":
    # input boxes for setting variables or determining parameters
    hs      = inputWithVar("Hs", "m", "Significant wave height", 0.0)
    tp      = inputWithVar("Tp","s","Peak wave period", 10.0)
    gamma   = inputWithVar("gamma","","Gamma", 3.3)
    propDir = inputWithVar("propDir","deg","Wave propagation direction", 0.0)
    
    # Fields create the dictionary for saving the config
    irgWave["Hs"] = hs
    irgWave["gamma"] = gamma
    irgWave["propDir"] = propDir
    irgWave["Tp"] = tp
    
    st.write("The frequency increment for slicing wave spectra")
    dfreq = st.number_input("dfreq", value=0.001)
    domega = dfreq * 2 * np.pi
    col1, col2 = st.columns(2)
    with col1:
        fmin = st.number_input("min. frequency [Hz]", value=0.0)
    with col2:
        fmax = st.number_input("max. frequency [Hz]", value=2.0)
    
    freq = np.arange(fmin, fmax+dfreq, dfreq)
    omega = freq * 2 * np.pi

    irgWave["omegaVec"] = list(omega)
    irgWave["freqVec"] = list(freq)

    # with st.expander("Irregular Wave Config"):
    #     st.json(irgWave)
    
env["wave"] = irgWave


st.write("\n\n\n\n\n\n\n\n")
st.header("Current 🌊")
st.warning("⚠️ Remember to save the config at the end")
current = create_current()

#st.write(st.session_state)

nLevels = st.number_input("Number of levels", value=2, min_value=2)
for i in range(nLevels):
    
    st.markdown(f"#### Level {i+1}")
    
    # Define the current velocity
    vel = inputWithVar(f"Uc{i+1}", "m/s", "Current velocity",0.0, i)

    # Define the current z-level
    zlevel = inputWithVar(f"zlevel{i+1}", "m", "Current z-level", 0.0, i)
    current["vel"].append(vel)
    current["zlevel"].append(zlevel)

st.write("#### Other parameters")
# Define the wake ratio
wakeRatio = inputWithVar("wR", "m", "Wake ratio", 1.0, i)
current["wakeRatio"] = wakeRatio

# Define the wave propagation direction
propDir = inputWithVar("propDir", "deg", "Wave propagation direction", 0.0, i)
current["propDir"] = propDir

env["current"] = current


if st.button("Save config"):
    with open(path + "/env.json", "w") as f:
        json.dump(env, f, indent = 4)
  
    st.success("✅ Config saved successfully!")