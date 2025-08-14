import streamlit as st
import json
import pandas as pd
import os
from utils.helpers import *
from utils.lottie import load_lottie_url, load_lottie_file, st_lottie_style1

from matplotlib import pyplot as plt
import numpy as np




st.markdown("---")
st.title("🔧 Variable Sampling")
path = st.session_state.workspace_path

st_lottie_style1(load_lottie_file("static/lotties/Anim_manMeditate.json"))


st.text("\n\n\n\n\n\n")
# --- File upload section ------------------------------------------------------------
st.subheader("Upload Configuration")

upload_method = st.radio(
    "Select configuration source",
    [ "Use saved configuration", "Upload JSON file"]
)
if upload_method == "Upload JSON file":
    uploaded_file = st.file_uploader("Upload a JSON file", type=["json"])
    if uploaded_file:
        try:
            data = json.load(uploaded_file)
            st.success("File successfully uploaded!")
        except json.JSONDecodeError:
            st.error("Error: Invalid JSON file. Please check the file format.")
else:
        # List available configurations
    # Find JSON files containing the keyword "var"
    config_files = [f for f in os.listdir(st.session_state.workspace_path) if f.endswith(".json") and "var" in f.lower()]
    if config_files:
        selected_config = st.selectbox("Select a configuration", config_files)
        with open(os.path.join(st.session_state.workspace_path, selected_config), "r") as f:
            data = json.load(f)
        st.success(f"Loaded configuration: {selected_config}")
    else:
        st.warning(f"No configuration files found in the '{st.session_state.workspace_path}' directory.")

if data:
    with st.expander("JSON Preview"):
        st.json(data)
    
    # --- Variable list ------------------------------------------------------------
    # Find variables in the JSON
    if "vars" in data:
        if "varNames" in data:
            all_vars = data["vars"]
            # Create a display names list that uses varNames when available and non-empty,
            # otherwise falls back to the corresponding item in vars
            display_names = []
            for i, var_name in enumerate(data["varNames"]):
                # Check if the var_name is empty (empty string, None, or just whitespace)
                if not var_name or (isinstance(var_name, str) and var_name.strip() == ""):
                    # Use the corresponding item from vars instead
                    display_names.append(data["vars"][i])
                else:
                    # Use the non-empty varName
                    display_names.append(var_name)
        else:
            # If varNames doesn't exist, just use vars
            all_vars = data["vars"]
            display_names = all_vars

    if all_vars:
        st.subheader("Variable List")
        # List all variables with their display names in a table
        st.table(
            {
                "Variable": display_names,
                "Unit": data["varUnits"],
                "Description": data["varDescription"]
            }
        )
        
        # --- Sampling setup ------------------------------------------------------------
        st.subheader("Sampling Setup")
        
        # Initialize sampling settings
        if 'sampling_settings' not in st.session_state:
            if "bounds" in data:
                st.session_state.sampling_settings = {
                    "method": "Random",
                    "num_samples": 100,
                    "seed": 42,
                    "min_values": [b[0] for b in data["bounds"]],
                    "max_values": [b[1] for b in data["bounds"]],
                    "selected_vars": [True] * len(all_vars)
                }
            else:
                st.session_state.sampling_settings = {
                    "method": "Random",
                    "num_samples": 100,
                    "seed": 42,
                    "min_values": [0] * len(all_vars),
                    "max_values": [1] * len(all_vars),
                    "selected_vars": [True] * len(all_vars)
                }
        

        tab1, tab2 = st.tabs(["Basic Sampling Method", "Advanced Sampling Method"])

        with tab1:
            # sampling method selection
            sampling_method = tab1.selectbox(
                "Select sampling method", 
                ["Random", "Grid", "Latin Hypercube"],
                index=["Random", "Grid", "Latin Hypercube"].index(st.session_state.sampling_settings["method"])
            )
            st.session_state.sampling_settings["method"] = sampling_method

            # Sampling parameters
            num_samples = st.number_input(
                "Number of samples", min_value=1, value=st.session_state.sampling_settings["num_samples"])
            st.session_state.sampling_settings["num_samples"] = num_samples
            
            # Random seed for reproducibility
            seed = st.number_input(
                "Random seed", min_value=0, value=st.session_state.sampling_settings["seed"])
            st.session_state.sampling_settings["seed"] = seed
            
            # Decimal places for sample values
            digits = st.number_input(
                "Decimal places", min_value=0, max_value=10, value=st.session_state.sampling_settings.get("digits", 2))
            st.session_state.sampling_settings["digits"] = digits
                
        with tab2:
            # Advanced sampling methods - we'll implement these later
            adv_sampling_method = st.selectbox(
                "Select advanced sampling method",
                ["Sobol", "Saltelli", "Morris"]
            )
        
        # --- Variable bounds and selection ------------------------------------------------------------
        st.subheader("Variable Bounds")
        
        
        # Create a table for variable selection and bounds
        for i, (var_name, display_name) in enumerate(zip(all_vars, display_names)):
            col1, col2, col3, col4 = st.columns([1, 2, 2, 1])
            
            with col1:
                st.text(display_name)
            
            with col2:
                min_val = st.number_input(
                    f"Min", value=float(st.session_state.sampling_settings["min_values"][i]), key=f"min_{i}")
                st.session_state.sampling_settings["min_values"][i] = min_val
            
            with col3:
                max_val = st.number_input(
                    f"Max", value=float(st.session_state.sampling_settings["max_values"][i]), key=f"max_{i}")
                st.session_state.sampling_settings["max_values"][i] = max_val
            
            with col4:
                include = st.checkbox("Include", value=st.session_state.sampling_settings["selected_vars"][i], key=f"include_{i}")
                st.session_state.sampling_settings["selected_vars"][i] = include
        with st.expander("Sampling Settings"):
            st.json(st.session_state.sampling_settings)

            
        # --- Generate samples ------------------------------------------------------------
        if st.button("Generate Samples"):
            # Get indices of selected variables
            selected_indices = [i for i, selected in enumerate(st.session_state.sampling_settings["selected_vars"]) if selected]
            
            if not selected_indices:
                st.warning("Please select at least one variable for sampling.")
            else:
                # Set random seed for reproducibility
                np.random.seed(st.session_state.sampling_settings["seed"])
                
                # Generate random samples
                samples = {}
                for i in selected_indices:
                    var_name = all_vars[i]
                    min_val = st.session_state.sampling_settings["min_values"][i]
                    max_val = st.session_state.sampling_settings["max_values"][i]
                    
                    # Generate uniform random samples between min and max
                    samples[var_name] = np.random.uniform(
                        low=min_val,
                        high=max_val,
                        size=st.session_state.sampling_settings["num_samples"]
                    )
                
                st.session_state.samples = samples
                # Create a DataFrame from the samples
                df_samples = pd.DataFrame(samples)
                
                # Display the samples
                st.subheader("Generated Samples")
                st.dataframe(df_samples)
                
                # --- Generate JSON struct ------------------------------------------------------------
                st.subheader("Results Structure")
                
                # Create the JSON struct
                def generate_results_struct(samples, selected_indices, all_vars, display_names):
                    """Generate results struct from samples"""
                    
                    # Get selected variable info
                    selected_vars = [all_vars[i] for i in selected_indices]
                    selected_display_names = [display_names[i] for i in selected_indices]
                    
                    # Create case matrix (rows = cases, columns = variables)
                    case_matrix = []
                    for i in range(st.session_state.sampling_settings["num_samples"]):
                        row = []
                        for var_name in selected_vars:
                            value = round(float(samples[var_name][i]), st.session_state.sampling_settings["digits"])
                            row.append(value)  # Ensure JSON serializable
                        case_matrix.append(row)
                    
                    # Generate info list string
                    info_parts = []
                    for case_idx in range(len(case_matrix)):
                        case_info_parts = []
                        for i, var_name in enumerate(selected_vars):
                            display_name = selected_display_names[i]
                            value = case_matrix[case_idx][i]
                            case_info_parts.append(f"{display_name}={value}")
                        case_info = ";".join(case_info_parts)
                        info_parts.append(case_info)
                    info_list = info_parts
                    
                    # Create the results structure
                    results_struct = {
                        "nCase": len(case_matrix),
                        "batchCasesID": 1,
                        "caseMatrix": case_matrix,
                        "infoList": info_list,
                        "savingDir": "results",
                        "variableNames": selected_display_names,
                        "samplingMethod": st.session_state.sampling_settings["method"],
                        "samplingSettings": {
                            "numSamples": st.session_state.sampling_settings["num_samples"],
                            "seed": st.session_state.sampling_settings["seed"],
                            "bounds": {
                                selected_display_names[i]: {
                                    "min": st.session_state.sampling_settings["min_values"][selected_indices[i]],
                                    "max": st.session_state.sampling_settings["max_values"][selected_indices[i]]
                                } for i in range(len(selected_indices))
                            }
                        }
                    }
                    
                    return results_struct
                
                # Generate the struct
                results_struct = generate_results_struct(samples, selected_indices, all_vars, display_names)
                
                # Store in session state
                st.session_state.results_struct = results_struct
                
                # Display the JSON struct
                st.json(results_struct)
                
                # Option to customize the struct
                with st.expander("Customize Results Structure"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        batch_id = st.number_input("Batch Cases ID", value=results_struct["batchCasesID"], min_value=1)
                        saving_dir = st.text_input("Saving Directory", value=results_struct["savingDir"])
                    
                    with col2:
                        custom_info = st.text_area("Custom Info List", value=results_struct["infoList"], height=100)
                    
                    if st.button("Update Results Structure"):
                        # Update the struct with custom values
                        results_struct["batchCasesID"] = batch_id
                        results_struct["savingDir"] = saving_dir
                        results_struct["infoList"] = custom_info
                        
                        st.session_state.results_struct = results_struct
                        st.json(results_struct)
                
                # Download options
                col1, col2 = st.columns(2)
                
                with col1:
                    # Download as JSON
                    json_str = json.dumps(results_struct, indent=2)
                    st.download_button(
                        label="Download Results JSON",
                        data=json_str,
                        file_name="results_struct.json",
                        mime="application/json",
                    )
                
                with col2:
                    # Download CSV (existing functionality)
                    csv = df_samples.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name="random_samples.csv",
                        mime="text/csv",
                    )
                
                # Visualize the distribution of samples using a checkbox
                show_plots = True #st.checkbox("Show distribution plots", value=False)
                
                if show_plots:
                    st.subheader("Sample Distributions")
                    # Set a smaller figure size
                    fig_width = 6  # width in inches
                    fig_height = 3  # height in inches
                    
                    for var_name in samples:
                        # Create figure with specified size
                        fig, ax = plt.subplots(figsize=(fig_width/2, fig_height/2))
                        ax.hist(samples[var_name], bins=20)
                        ax.set_title(f"Distribution of {var_name}")
                        ax.set_xlabel("Value")
                        ax.set_ylabel("Frequency")
                        st.pyplot(fig)


