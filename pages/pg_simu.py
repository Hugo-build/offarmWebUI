import streamlit as st
import json
import os


path = st.session_state.workspace_path
st.title("Simulation 🚀")

simulator = st.selectbox("offarmLab", options=["offarmLab", "other"])

if simulator == "offarmLab":
    # ------------------------------------------------------------------------------------------------
    # QSmoor calculation
    st.header("QSmoor Calculation Settings")

    QSmoor_calc_enabled = st.checkbox("Enable QSmoor Calculation", value=True)
    QSmoor_calc_init = st.checkbox("Initialize QSmoor Calculation", value=False)




    # ------------------------------------------------------------------------------------------------
    # Static simulation
    st.header("Static Simulation Settings")

    static_enabled = st.checkbox("Enable Static Simulation", value=True)

    if static_enabled:
        with st.expander("Static Simulation Parameters", expanded=True):
            static_iterations = st.number_input("Number of Iterations", 
                min_value=1, value=100, step=10)
            static_tolerance = st.number_input("Tolerance", 
                min_value=1e-10, value=1e-6, format="%.0e")
            static_solver = st.selectbox("Solver Method",
                options=["newton", "broyden", "fixed-point"])

    # ------------------------------------------------------------------------------------------------
    # Dynamic simulation
    st.header("Dynamic Simulation Settings")

    dynamic_enabled = st.checkbox("Enable Dynamic Simulation", value=True)

    if dynamic_enabled:
        # Numerical method
        with st.expander("Numerical Method", expanded=True):
            numerical_method = st.selectbox("Method",
                options=[ "rk45",  "rk23", "rk4", "rk2", "Euler"])
            numerical_tolerance = st.number_input("Method Tolerance",
                min_value=1e-10, value=1e-6, format="%.0e")
        
        # simulation time
        with st.expander("Time Settings", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                start_time = st.number_input("Start Time", value=0.0)
            with col2:
                end_time = st.number_input("End Time", value=400.0)
            
            # simulation time step
            time_step = st.number_input("Time Step", 
                min_value=0.0001, value=0.1, format="%.4f")

    # Create configuration dictionary
    config = {
        "simulator": simulator,
        "static_simu": {
            "enabled": static_enabled,
            "parameters": {
                "iterations": static_iterations,
                "tolerance": static_tolerance,
                "solver_method": static_solver
            }
        } if static_enabled else None,
        "dynamic_simu": {
            "enabled": dynamic_enabled,
            "numerical_method": {
                "method": numerical_method,
                "tolerance": numerical_tolerance
            },
            "time_settings": {
                "tStart": start_time,
                "tEnd": end_time,
                "dt": time_step
            }
        } if dynamic_enabled else None,
        "QSmoor_calc": {
            "init": QSmoor_calc_init,
            "enabled": QSmoor_calc_enabled
        }
    }

    # Add a button to start simulation
    if st.button("Save Simulation Settings"):
        #st.json(config)  # Display the configuration for debugging
        # save the configuration to a json file
        with open(path+"/simu_config.json", "w") as f:
            json.dump(config, f, indent=4)
            st.success(f"Simulation settings saved to \"{path}/simu_config.json\"")




