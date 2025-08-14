import streamlit as st
import numpy as np

from utils.helpers import *
from core.offarm.Cable import Cable
from core.offarm.geo3D import ZrotWithProj

import os
import io
import json
import contextlib
import traceback
import plotly.graph_objects as go


st.title("Line Type 📏")
path = st.session_state.workspace_path



# Red subtitle
st.markdown("## <span style='color: #000000;'>Anchored Line Configuration</span>", unsafe_allow_html=True)

line_type = st.selectbox("Select the line type", ["Anchored Line", 
                                                    "Shared Line"])
if line_type == "Anchored Line":
    # Display cable diagram using monospace font
    st.markdown("""
    ```
    # =============================
    #        V                    %      The anchored line is 
    #     H__|                    %      a single fairlead line
    #         \                   %      connecting to a single vessel
    #          \                  %      The other end is anchored to the seabed
    #           \                 %
    #             \               %
    #               \             %
    #                 \ _ _ _ __  %
    #                             %
    #   z                         %
    #   |__x                      %
    # =============================
    ```
    """)
elif line_type == "Shared Line":
    st.markdown(""" 
    ```
    # ===========================
    #    V                       %         The shared line is 
    # H__|                       %         a dual fairlead line
    #     \                      %         connecting to dual vessels
    #      \               /     % 
    #       \             /      %
    #         \         /        %
    #           \ _ _ /          %
    #                            %
    #   z                        %
    #   |__x                     %
    # ===========================
    ```
    """)


# Create a form for cable parameters
with st.form("cable_parameters"):
    # Basic parameters
    st.subheader("Basic Parameters")
    col1, col2 = st.columns(2)
    
    with col1:
        n_seg = st.number_input("Number of Segments", min_value=1, value=2, step=1)
        nodes_per_seg = st.text_input("Nodes per Segment", value="30, 30")
        area = st.text_input("Cross-sectional Area (m²)", value="0.01, 0.006")
        youngs_modulus = st.text_input("Young's Modulus (Pa)", value="1e9/0.01, 7.64e8/0.006")
    
    with col2:
        gravity = st.number_input("Gravity (m/s²)", value=9.81)
        density = st.number_input("Water Density (kg/m³)", value=1025.0)
        segment_lengths = st.text_input("Segment Lengths (m)", value="100, 1000")
        touch_down_seg = st.number_input("Touchdown Segment", value=2, min_value=1, step=1)
    
    # End point coordinates
    st.subheader("End Point Coordinates")
    col3, col4 = st.columns(2)
    
    with col3:
        x2f = st.number_input("X Fairlead-to-Anchor Distance (m)", value=1030.0)
    with col4:
        z2f = st.number_input("Z Fairlead-to-Anchor Distance (m)", value=-290.0)
    
    # Load calculation parameters
    st.subheader("Load Calculation Parameters")
    col5, col6 = st.columns(2)
    
    with col5:
        load_step = st.number_input("Load Step", value=1, min_value=1)
    with col6:
        load_increment = st.number_input("Load Increment", value=50)
    
    # Submit button
    submitted = st.form_submit_button("Calculate Load-Displacement Relationship")



# =====================================================================================
# Use the submitted form to further calculate the cable parameters
# =====================================================================================
if submitted:
    try:
        # Parse input lists with explicit type conversion
        nodes_list = [int(float(x.strip())) for x in nodes_per_seg.split(',')]  # Convert to float first, then int
        area_list  = [float(x.strip()) for x in area.split(',')]
        e_list     = [float(eval(x.strip())) for x in youngs_modulus.split(',')]  # Convert eval result to float
        s_list     = [float(x.strip()) for x in segment_lengths.split(',')]
        
        # Calculate weights
        w_list = [
            3 - np.pi/4 * 0.013**2 * density * gravity,
            100 * gravity
        ]
        
        # Create Cable object
        cable = Cable()
        cable.Nseg = n_seg
        cable.NnodesPerSeg = nodes_list
        cable.Nnodes = sum(nodes_list)
        cable.A = area_list
        cable.E = e_list
        cable.w = w_list
        cable.s = s_list
        cable.length = sum(s_list)
        cable.touchDownSeg = touch_down_seg
        cable.X2F = x2f
        cable.Z2F = z2f
        
        # ----------------------------------------------------------------
        # Calculate cable shape 
        #     toDo: [] add switch for line type
        load_increment = int(load_increment)
        
        # Capture console output during loadDisCal
        console_output = io.StringIO()
        with contextlib.redirect_stdout(console_output):
            cable.loadDisCal(1, load_increment)
        
        # Display the captured output in an expander
        with st.expander("Show Calculation Details", expanded=False):
            st.text(console_output.getvalue())
        
        # Plot figure of tension vs. fairlead-to-anchor distance
        fig_ld = go.Figure()
        fig_ld.add_trace(go.Scatter(
            x=cable.XX2anch,
            y=cable.HH,
            mode='markers',
            name='Horizontal Tension',
            line=dict(color='blue', width=2)
        ))

        fig_ld.update_layout(
            title="Tension vs. Fairlead-to-Anchor Distance",
            xaxis_title="Fairlead-to-Anchor Distance (m)",
            yaxis_title="Tension (N)",
            width=800,
            height=600
        )
        st.plotly_chart(fig_ld, use_container_width=True)

        # ----------------------------------------------------------------
        # Calculate cable shape 
        
        # Continue with shapeCal and plotting
        cable.shapeCal(1)
        cable_dict = cable.toDict()
        
        # Store the cable_dict in session state so it persists between reruns
        st.session_state.cable_dict = cable_dict
        
        with st.expander("Cable Config"):
            st.json(cable_dict)

        # ----------------------------------------------------------------
        # Plot results
        fig = go.Figure()
            
        # Add cable shape
        fig.add_trace(go.Scatter3d(
            x=cable.shape_loc[0,:],
            y=cable.shape_loc[1,:],
            z=cable.shape_loc[2,:],
            mode='lines',
            name='Cable Shape',
            line=dict(color='blue', width=2)
        ))
        
        # Update layout
        # fig.update_layout(
        #     title="Cable Configuration",
        #     xaxis_title="X Position (m)",
        #     yaxis_title="Y Position (m)",
        #     zaxis_title="Z Position (m)",
        #     showlegend=True,
        #     width=800,
        #     height=600
        # )
        # Display plot
        st.plotly_chart(fig, use_container_width=True)
        
        # ----------------------------------------------------------------  
        # Display calculated parameters
        st.subheader("Calculated Parameters")
        col7, col8 = st.columns(2)
        
        with col7:
            st.write("Total Length:", cable.length, "m")
            st.write("Total Nodes:", cable.Nnodes)
        
        with col8:
            st.write("Maximum Horizontal Tension:", np.max(cable.HH),"N")
            st.write("Maximum Vertical Tension:", np.max(cable.VV),"N")
        
    except Exception as e:
        error_details = traceback.format_exc()
        st.error(f"Error in cable calculation: {str(e)}")
        st.error(f"Error location:\n```\n{error_details}\n```")
        st.info("Please check your input parameters and try again.")

# Move the save button outside the submitted block
# This way it will always appear if there's cable data in the session state
if 'cable_dict' in st.session_state:
    if st.button("Save Cable Config"):
        with open(path + "/lineType.json", "w") as f:
            json.dump(st.session_state.cable_dict, f, indent=4)
        st.success("✅ Cable config saved successfully!")