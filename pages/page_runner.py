import streamlit as st
import os
import json
import numpy as np
import pandas as pd

file_inp = 'usr0/INPUT_manifest.json';
results_pre = {
    "nCase": 1,
    "batchCasesID": 1,
    "varNames": ["Hs", "Tp", "Uc1", "waveDir", "currentDir"],
    "caseMatrix": np.array([[0, 20, 0.5, 0, 0]], dtype=float),
    "infoList": [],
    "savingDir": "results"
}

st.title("Runner")
col1,_,_ = st.columns(3)
with col1:
    simulator = st.selectbox("simulator", options=["offarmLab", "other"])

if simulator == "offarmLab":
    st.info("offarmLab is a simulation code package deployed on MATLAB environment. \n"
            "The package supports time domain simulation of moored vessels using catenary lines.")
    try:
        import matlab.engine 
        st.success("MATLAB Engine API for Python is imported.")
        
    except ImportError:
        st.error("MATLAB Engine API for Python is not installed. Please install it using the following command:")
        st.code("pip install matlab.engine")

        with st.expander("Requirements for MATLAB Integration"):
            st.markdown("""
            # Requirements for MATLAB Integration

            ## Initial Setup
            1. Install MATLAB Engine API for Python:
            ```bash
            cd "matlabroot/extern/engines/python"
            python setup.py install
            ```

            2. Install Required Python Packages:
            ```bash
            pip install matlab.engine
            ```

            3. Verify Configuration:
            - Ensure `INPUT_manifest.json` exists in the `usr0` directory
            - Check that MATLAB Engine is properly installed and configured
            - Verify all paths match your MATLAB simulation directory structure

            ## Important Notes
            - **Directory Structure**: Ensure all paths align with your `simOffarm.m` configuration
            - **Dependencies**: Verify presence of required MATLAB dependencies:
            - `core/offarmLab` (root)
            - `core/offarmLab/utils`
            - `core/offarmLab/waves`
            - `core/offarmLab/forces`
            - `core/offarmLab/viz`
            - `core/offarmLab/io`
            - `core/offarmLab/hydros`
            - `core/offarmLab/staticCables`
            - `core/offarmLab/integrates`

            ## Error Handling
            - The system includes built-in error handling for MATLAB operations
            - Any MATLAB errors will be caught and displayed in the interface

            ## Available Enhancements
            You can extend this interface with:
            - ✨ Additional input parameters
            - 📊 Direct visualization of simulation results
            - 📈 Results visualization tools
            - 🔄 Batch processing capabilities
            - ✅ Parameter validation
            - 💾 Configuration save/load functionality

            ---
            *For technical support or questions about implementation details, please contact the development team.*
            """)


    if "eng" not in st.session_state:
        with st.spinner("Starting MATLAB engine..."):
            st.session_state.eng = matlab.engine.start_matlab()



    def run_simflowSimple(file_inp, results_pre):
        
        try:
            # Convert Python dict to MATLAB struct
            matlab_struct = st.session_state.eng.struct(results_pre)
            
            # Run simFlow
            st.session_state.eng.simOffarm(file_inp, matlab_struct, nargout=0)
            
            # Close MATLAB engine
            st.session_state.eng.quit()

            # clear the session state of eng
            st.session_state.eng = None
            
            return True, "Simulation completed successfully"
            
        except Exception as e:
            return False, f"Error running simulation: {str(e)}"

    # Initialize MATLAB paths via init function
    st.session_state.eng.addpath("core/offarmLab")
    try:
        st.session_state.eng.initOffarmLab(nargout=0)
    except Exception:
        # Fallback to manual adds if init not found
        st.session_state.eng.addpath("core/offarmLab/utils")
        st.session_state.eng.addpath("core/offarmLab/waves")
        st.session_state.eng.addpath("core/offarmLab/forces")
        st.session_state.eng.addpath("core/offarmLab/viz")
        st.session_state.eng.addpath("core/offarmLab/io")
        st.session_state.eng.addpath("core/offarmLab/hydros")
        st.session_state.eng.addpath("core/offarmLab/staticCables")
        st.session_state.eng.addpath("core/offarmLab/integrates")
    st.session_state.eng.addpath("usr0")


    if "varNames" in results_pre and "caseMatrix" in results_pre:
        st.text("Found variables and cases:")
        cm = np.asarray(results_pre["caseMatrix"])
        cm = np.atleast_2d(cm)
        if cm.shape[1] != len(results_pre["varNames"]):
            st.error(f"Column mismatch: caseMatrix has {cm.shape[1]} cols but varNames has {len(results_pre['varNames'])}.")
        else:
            df = pd.DataFrame(cm, columns=results_pre["varNames"])
            st.table(df)

    if st.button("Run Simulation"):
        # Show running status
        with st.spinner("Running simulation..."):
            success, message = run_simflowSimple("usr0/INPUT_manifest.json", results_pre)
        
        if success:
            st.success(message)
            # You can add code here to display results
            
        else:
            st.error(message)
            st.session_state.eng.quit()
    