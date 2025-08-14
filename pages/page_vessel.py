import streamlit as st
import os
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import trimesh

from utils.visualization import load_json_vesselMesh, visualize_vessel
from utils.lottie import load_lottie_file, st_lottie_style1

# -----------------------------------------
#            Load Path
path = st.session_state.workspace_path
#            Load Defaults
if os.path.exists("defaults.json"): 
    with open("defaults.json", "r") as f:
        defaults = json.load(f)
else:
    defaults = {}
# -----------------------------------------

st.title("Vessel 🚢")
st_lottie_style1(load_lottie_file("static/lotties/Anim_vessel.json"))
st.warning("⚠️ Remeber to save the config at the end")

# Create or load vessels' configuration
if not os.path.exists(path+"/vessels.json"):
    vessels = {
        "vessel": []
    }
    with open(path+"/vessels.json", "w") as f:
        json.dump(vessels, f, indent=4)
else:
    with open(path+"/vessels.json", "r") as f:
        vessels = json.load(f)

st.session_state.vessels = vessels

st.subheader("Vessel Management")

# Display existing vessels and option to delete or add a new vessel
vessel_names = [vessel["name"] for vessel in vessels["vessel"]]
vessel_names.append("+ Add New Vessel")

selected_vessel_name = st.selectbox("Select a vessel to configure", vessel_names)

if selected_vessel_name == "+ Add New Vessel":
    with st.form("Add New Vessel"):
        new_vessel_name = st.text_input("Vessel Name", placeholder="Enter vessel name")
        submit_button = st.form_submit_button("Create Vessel")

    if submit_button and new_vessel_name:
            # Add a new vessel
            new_vessel = {
                "name": "",
                "posGlobal": [],
                "MM": np.zeros((6,6)),
                "MMaInf": [],
                "BBlin": [],
                "BBquad": [],
                "CClin": [],
                "retarData":{
                    "dtau": [],
                    "tau": [],
                    "k11": [],
                    "k22": [],
                    "k33": [],
                    "k44": [],
                    "k55": [],
                    "k66": [],
                    "k15": [],
                    "k24": []
                },
                "AAw": [],
                "BBw": [],
                "w":[],
                "ZCOG":[],
                "fairleadPos_init":[],
                "fairleadIndex":[],
                "calDoF":[],
                "AlineSlave":[],
                "SlineSlave":[],
                "attachNodePos_init":[],
                "attachNodePos_init": [],
                "attachNodeCd": [],
                "attachNodeArea": [],
                "attachNodeVec": [],
                "attachNodePos": [],
                "ElType": ["cylinder", "net"],
                "ElIndex": []  
            }
            vessels["vessel"].append(new_vessel)
            with st.expander("New Vessel"):
                st.json(new_vessel)

            # --- Set the vessel Mass & Inertia ---
            st.markdown("---")
            st.subheader("Set the vessel Mass & Inertia")

            # Mass
            m = st.number_input("Mass", value=1000000.0)
            
            # Inertia
            col1, col2, col3 = st.columns(3)
            with col1:
                
                Ixx = st.number_input("Ixx", value=1000000.0)
                Iyz = st.number_input("Iyz", value=0.0)
            with col2:
                Iyy = st.number_input("Iyy", value=1000000.0)
                Ixz = st.number_input("Ixz", value=0.0)
            with col3:
                Izz = st.number_input("Izz", value=1000000.0)
                Ixy = st.number_input("Ixy", value=0.0)
            
            vessels["vessel"][-1]["MM"][0,0] = m
            vessels["vessel"][-1]["MM"][1,1] = Ixx
            vessels["vessel"][-1]["MM"][2,2] = Iyy
            vessels["vessel"][-1]["MM"][3,3] = Izz
            vessels["vessel"][-1]["MM"][1,2] = Iyz
            vessels["vessel"][-1]["MM"][1,3] = Ixz
            vessels["vessel"][-1]["MM"][2,3] = Ixy

            # show the MM matrix
            st.write(vessels["vessel"][-1]["MM"])

            # --- Set the vessel hydrodynamic coefficients ---
            st.markdown("---")
            st.subheader("Set the vessel hydrodynamic coefficients")

            vessels["vessel"][-1]["BBlin"] = np.zeros((6,6))
            vessels["vessel"][-1]["BBquad"] = np.zeros((6,6))
            vessels["vessel"][-1]["CClin"] = np.zeros((6,6))

            # show the BBlin matrix
            st.write(vessels["vessel"][-1]["BBlin"])

else:
    #st.json(vessels["vessel"][vessel_names.index(selected_vessel_name)])
    selected_vessel = vessels["vessel"][vessel_names.index(selected_vessel_name)]

    # ---- select a geometry file --------------------------------------------------------------
    geometry_file_upload = None
    geometry_file_upload = st.file_uploader("Upload a geometry file")
    
    # defaults["geometry_file"] = geometry_file
    # with open("defaults.json", "w") as f:
    #     json.dump(defaults, f, indent=4)
    if geometry_file_upload:
        st.session_state.geometry_file = geometry_file_upload
    else:
        st.session_state.geometry_file = None
    

    # print(geometry_file)
    if st.session_state.geometry_file and st.session_state.geometry_file.name.endswith(".json"):
        # Load the geometry
        vesselGeometry = load_json_vesselMesh(st.session_state.geometry_file)
        vesselGeometry.translate(selected_vessel["posGlobal"])
        # Create and display the visualization
        st.write("loading the figure...")
        fig = go.Figure()
        fig = visualize_vessel(vesselGeometry, fig)
        with st.spinner("Loading figure..."):
            st.plotly_chart(fig, use_container_width=True)

    elif st.session_state.geometry_file and st.session_state.geometry_file.name.endswith(".obj"):
        # Load the geometry
        # print(geometry_file)
        vesselGeometry = trimesh.load(st.session_state.geometry_file,file_type="obj")

        # Create and display the visualization
        fig = go.Figure()
        # Create the 3D visualization
        fig = go.Figure(data=[
            go.Mesh3d(
                x=vesselGeometry.vertices[:, 0],
                y=vesselGeometry.vertices[:, 1],
                z=vesselGeometry.vertices[:, 2],
                i=vesselGeometry.faces[:, 0],
                j=vesselGeometry.faces[:, 1],
                k=vesselGeometry.faces[:, 2],
                opacity=1,
                color='rgb(5, 151, 164)'
            )
        ])

        # Update the layout
        fig.update_layout(
            scene=dict(
                aspectmode='data',  # or 'cube' for equal aspect ratio
                camera=dict(
                    up=dict(x=0, y=0, z=1),
                    center=dict(x=0, y=0, z=0),
                    eye=dict(x=1.5, y=1.5, z=1.5)
                )
            ),
            margin=dict(l=0, r=0, t=0, b=0)
        )
        with st.spinner("Loading figure..."):
            st.plotly_chart(fig, use_container_width=True)

    else:
        st.write("No geometry file uploaded")


# Create tabs for different vessel properties
tab1, tab2, tab3 = st.tabs([
    "Basic Properties", 
    "Hydrodynamic Coefficients",
    "Fairleads & Elements"
])


with st.expander("Vessel configuration"):
    st.json(selected_vessel)

with tab1:
    st.subheader("Basic Properties 🆔") 
    with st.form("basic_properties"):
        # ---------------------------------------------------------------------------------------
        # Name and position
        name = st.text_input("Vessel Name", value=selected_vessel["name"])
        # ---------------------------------------------------------------------------------------
        # Global Position
        st.write("Global Position")
        col1, col2, col3 = st.columns(3)
        with col1:
            pos_x = st.number_input("X Position (m)", value=float(selected_vessel["posGlobal"][0]))
        with col2:
            pos_y = st.number_input("Y Position (m)", value=float(selected_vessel["posGlobal"][1]))
        with col3:
            pos_z = st.number_input("Z Position (m)", value=float(selected_vessel["posGlobal"][2]))
        
        # ---------------------------------------------------------------------------------------
        # Mass and Inertia
        st.write("Mass and Inertia")
        selected_vessel["MM"] = np.array(selected_vessel["MM"])
        col1,_,_  = st.columns(3)
        with col1:
            mass = st.number_input("Mass (kg)", value=float(selected_vessel["MM"][0,0]))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            Ixx = st.number_input("Ixx (kg.m^2)", value=float(selected_vessel["MM"][1,1]))
            Iyz = st.number_input("Iyz (kg.m^2)", value=float(-selected_vessel["MM"][4,5]))
        with col2:
            Iyy = st.number_input("Iyy (kg.m^2)", value=float(selected_vessel["MM"][2,2]))
            Ixz = st.number_input("Ixz (kg.m^2)", value=float(-selected_vessel["MM"][5,3]))
        with col3:
            Izz = st.number_input("Izz (kg.m^2)", value=float(selected_vessel["MM"][3,3]))
            Ixy = st.number_input("Ixy (kg.m^2)", value=float(-selected_vessel["MM"][3,4]))

        # ---------------------------------------------------------------------------------------
        # Center of Gravity
        st.markdown("---")
        st.write("Center of Gravity")
        zcog = st.number_input("Z-COG (m)", value=float(selected_vessel["ZCOG"]))
        
        # ---------------------------------------------------------------------------------------
        # Degrees of Freedom
        st.markdown("---")
        st.write("Degrees of Freedom")
        cal_dof = st.number_input("Calculated Degrees of Freedom", value=int(selected_vessel["calDoF"]), min_value=0, max_value=6)
        
        submit_basic = st.form_submit_button("Update Basic Properties")
        if submit_basic:
            selected_vessel["name"] = name
            selected_vessel["posGlobal"] = [pos_x, pos_y, pos_z]
            selected_vessel["ZCOG"] = zcog
            selected_vessel["calDoF"] = cal_dof
            # mass in surge, sway, heave
            selected_vessel["MM"][0,0] = mass
            selected_vessel["MM"][1,1] = mass
            selected_vessel["MM"][2,2] = mass
            # Inertia in roll, pitch, yaw
            selected_vessel["MM"][3,3] = Ixx
            selected_vessel["MM"][4,4] = Iyy
            selected_vessel["MM"][5,5] = Izz
            # Inertia in cross terms
            selected_vessel["MM"][3,4] = -Ixy; selected_vessel["MM"][4,3] = -Ixy
            selected_vessel["MM"][3,5] = -Ixz; selected_vessel["MM"][5,3] = -Ixz
            selected_vessel["MM"][4,5] = -Iyz; selected_vessel["MM"][5,4] = -Iyz
            st.success("✅ Basic properties updated!")

with tab2: 
    st.subheader("Hydrodynamic Coefficients 🌐")
    # ---------------------------------------------------------------------------------------
    st.write("Added Mass Matrix at Infinity Frequency")
    # 
    # Convert MMaInf to DataFrame if it exists, otherwise create a new one
    if "MMaInf" in selected_vessel and len(selected_vessel["MMaInf"]) > 0:
        mma_inf = np.array(selected_vessel["MMaInf"])
    else:
        mma_inf = np.zeros((6, 6))
        
    # Create DataFrame with row and column labels
    dof_labels = ['Surge', 'Sway', 'Heave', 'Roll', 'Pitch', 'Yaw']
    df_mma_inf = pd.DataFrame(
        mma_inf,
        columns=dof_labels,
        index=dof_labels
    )
    
    # Make the DataFrame editable
    edited_df_mma_inf = st.data_editor(
        df_mma_inf,
        key="mma_inf_editor",
        use_container_width=True,
        hide_index=False,
        num_rows="fixed"
    )
    
    # Add a button to update the MMaInf matrix
    if st.button("Update Added Mass Matrix"):
        selected_vessel["MMaInf"] = edited_df_mma_inf.values.tolist()
        st.success("✅ Added mass matrix updated!")


    st.markdown("---")
    # ---------------------------------------------------------------------------------------
    st.write("linear Damping Matrix")
        # Convert BBlin to DataFrame
    if "BBlin" in selected_vessel and len(selected_vessel["BBlin"]) > 0:
        bb_lin = np.array(selected_vessel["BBlin"])
    else:
        bb_lin = np.zeros((6, 6))
        
    df_bb_lin = pd.DataFrame(
        bb_lin,
        columns=dof_labels,
        index=dof_labels
    )
    
    edited_df_bb_lin = st.data_editor(
        df_bb_lin,
        key="bb_lin_editor",
        use_container_width=True,
        hide_index=False,
        num_rows="fixed"
    )
    
    if st.button("Update Linear Damping Matrix"):
        selected_vessel["BBlin"] = edited_df_bb_lin.values.tolist()
        st.success("✅ Linear damping matrix updated!")
    st.markdown("---")
    # ---------------------------------------------------------------------------------------
    st.write("Stiffness Matrix (CClin)")
            
    # Convert CClin to DataFrame
    if "CClin" in selected_vessel and len(selected_vessel["CClin"]) > 0:
        cc_lin = np.array(selected_vessel["CClin"])
    else:
        cc_lin = np.zeros((6, 6))
        
    df_cc_lin = pd.DataFrame(
        cc_lin,
        columns=dof_labels,
        index=dof_labels
    )
    
    edited_df_cc_lin = st.data_editor(
        df_cc_lin,
        key="cc_lin_editor",
        use_container_width=True,
        hide_index=False,
        num_rows="fixed"
    )
    
    if st.button("Update Restoring Matrix"):
        selected_vessel["CClin"] = edited_df_cc_lin.values.tolist()
        st.success("✅ Restoring matrix updated!")

    # ----------------------------------------------------------------------------------------
    st.markdown("---")
    st.write("Radiation & Retardation")
    if "retardation" in selected_vessel and len(selected_vessel["retardation"]) > 0:
        retarData = selected_vessel["retardation"]
    else:
        st.write("No retardation data is found, need to calculate from radiation data")
        if "radiation" in selected_vessel and len(selected_vessel["radiation"]["omega"]) > 0 and len(selected_vessel["radiation"]["A_omega"]) > 0 and len(selected_vessel["radiation"]["B_omega"]) > 0:
            radiation = selected_vessel["radiation"]
        else:
            st.warning("No memory effect is defined, please add the retardation data or radiation data")
            

    # ----------------------------------------------------------------------------------------
    
with tab3:
    st.subheader("Fairleads 🪢")
    # ----------------------------------------------------------------------------------------
    
    st.write("Fairleads")
    if "fairleadPos_init" in selected_vessel and len(selected_vessel["fairleadPos_init"]) > 0:
        selected_vessel["fairleadPos_init"] = np.array(selected_vessel["fairleadPos_init"])
        nFairlead = np.size(selected_vessel["fairleadPos_init"], 1)
        for i in range(nFairlead):
            st.markdown("---")
            st.write(f"Fairlead {i+1}")
            col1, col2, col3 = st.columns(3)
            with col1:
                x = st.number_input(
                    "X (m)", 
                    value=float(selected_vessel["fairleadPos_init"][0,i]),
                    key=f"fairlead_{i}_x"  # Unique key for X coordinate
                )    
            with col2:
                y = st.number_input(
                    "Y (m)", 
                    value=float(selected_vessel["fairleadPos_init"][1,i]),
                    key=f"fairlead_{i}_y"  # Unique key for Y coordinate
                )
            with col3:
                z = st.number_input(
                    "Z (m)", 
                    value=float(selected_vessel["fairleadPos_init"][2,i]),
                    key=f"fairlead_{i}_z"  # Unique key for Z coordinate
                )
            selected_vessel["fairleadPos_init"][0,i] = x
            selected_vessel["fairleadPos_init"][1,i] = y
            selected_vessel["fairleadPos_init"][2,i] = z
    else:
        st.write("No fairlead position is defined, please add the fairlead position")
