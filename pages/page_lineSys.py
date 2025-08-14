import streamlit as st
import json
import numpy as np
import copy
import pandas as pd
import plotly.graph_objects as go

from core.offarm.Cable import Cable
from utils.helpers import one2zero


st.title("Line System 📏")
path = st.session_state.workspace_path

st.warning("⚠️ Remeber to save the config at the end")

# Create or load line system's configuration
# upload the line system's configuration file
lineSys = st.file_uploader("Upload the line system's configuration file", type="json")
if lineSys is not None:
    lineSys = json.load(lineSys)

    if "lineTypeFile" in lineSys:
        lineTypes = json.load(open(path + "/" + lineSys["lineTypeFile"]))
else:
    lineTypes = st.file_uploader("Upload the line types' configuration file", type="json")
    if lineTypes is not None:
        lineTypes = json.load(lineTypes)

with st.expander("Line System Config"):
    st.json(lineSys)

if "infoList" in lineTypes and isinstance(lineTypes["infoList"], list):
    with st.expander("Line Types Config"):
        st.json(lineTypes["infoList"])


# ----------------------------------------------------------------
# Auto change index from 1 to 0
lineSys["anchorLineType"] = one2zero(lineSys["anchorLineType"])
lineSys["sharedLineType"] = one2zero(lineSys["sharedLineType"])
lineSys["anchorLinePair"] = one2zero(lineSys["anchorLinePair"])
lineSys["sharedLinePair"] = one2zero(lineSys["sharedLinePair"])

# ----------------------------------------------------------------
# Replace the existing selectbox approach with tables
st.write("### Assign line types")

if lineSys["nAnchorLine"] > 0:
    st.write("##### Anchor Lines")
    if "anchorLineType" in lineSys and len(lineSys["anchorLineType"]) == lineSys["nAnchorLine"]:
        # Create a table to display anchor lines and their types
        anchor_data = []
        
        for i in range(lineSys["nAnchorLine"]):
            line_type_id = lineSys["anchorLineType"][i]+1
            line_type_info = "N/A"
            
            # Look up the line type info if available
            if "infoList" in lineTypes and isinstance(lineTypes["infoList"], list):
                line_type_info = lineTypes["infoList"][line_type_id]
            
            # Get the anchor line pair info
            if "anchorLinePair" in lineSys and i < len(lineSys["anchorLinePair"]):
                pair_info = f"Anchor {lineSys['anchorLinePair'][i][0]+1} - Fairlead {lineSys['anchorLinePair'][i][1]+1}"
            else:
                pair_info = "Unknown"
            
            anchor_data.append([i+1, line_type_id, line_type_info, pair_info])
        
        # Display the data as a table
        anchor_df = pd.DataFrame(
            anchor_data, 
            columns=["Line #", "Type #", "Type Name", "Connection"]
        )
        st.table(anchor_df)
    else:
        st.write("No anchor line types assigned")

if lineSys["nSharedLine"] > 0:
    st.write("##### Shared Lines")
    if "sharedLineType" in lineSys and len(lineSys["sharedLineType"]) == lineSys["nSharedLine"]:
        # Create a table to display shared lines and their types
        shared_data = []
        
        for i in range(lineSys["nSharedLine"]):
            line_type_id = lineSys["sharedLineType"][i]+1
            line_type_info = "N/A"

            # Look up the line type info if available
            if "infoList" in lineTypes and isinstance(lineTypes["infoList"], list):
                line_type_info = lineTypes["infoList"][line_type_id]

            # Get the shared line pair info
            if "sharedLinePair" in lineSys and i < len(lineSys["sharedLinePair"]):
                pair_info = f"Fairlead {lineSys['sharedLinePair'][i][0]+1} - Fairlead {lineSys['sharedLinePair'][i][1]+1}"
            else:
                pair_info = "Unknown"
            
            shared_data.append([i+1, line_type_id, line_type_info, pair_info])
            
        # Display the data as a table
        shared_df = pd.DataFrame(
            shared_data, 
            columns=["Line #", "Type #", "Type Name", "Connection"]
        )
        st.table(shared_df)
    else:
        st.write("No shared line types assigned")
    
    

    # lineSys = {
    #     "nbod": 0,
    #     "calDoF": [],
    #     "nDoF": 0,
    #     "bodPos_init": [],
    #     "fairleadPos_init": [],
    #     "anchorPos_init": [],
    #     "anchorLineType": [],
    #     "SharedLineType": [],
    #     "anchorLinePair": [],
    #     "nAnchorLine": 0,
    #     "sharedLinePair": [],
    #     "nSharedLine": 0,
    #     "fairleadPos": [],
    #     "Aline_FH": [],
    #     "Aline_FV": [],
    #     "Aline_proj2xy": [],
    #     "Sline_FH": [],
    #     "Sline_FV": [],
    #     "Sline_proj2xy": []   
    # }

    # st.session_state.lineSys = lineSys
    
    # st.info("The current support is limited to catenary line system only")
    # col1, col2 = st.columns(2)
    # with col1:
    #     nbod = st.number_input("Number of bodies", value=0)
    
    
    # if nbod > 0:
    #     # Crate input fields for each body
    #     st.subheader("Vessel Positions and Fairleads")

    #     body_tabs = st.tabs([f"Vessel {i+1}" for i in range(nbod)])
    #     # Store fairlead counts for each body
    #     fairlead_counts = []

    #     for i, tab in enumerate(body_tabs):
    #         with tab:
    #             st.write(f"##### Vessel {i+1} Positions")

    #             # Body position
    #             st.write("Initial Position")
    #             pos_cols = st.columns(3)
    #             with pos_cols[0]:
    #                 x_pos = st.number_input(f"X Position (m) - Body {i+1}", 
    #                                     value=float(lineSys["bodPos_init"][i][0]) if i < len(lineSys["bodPos_init"]) else 0.0,
    #                                     key=f"x_pos_body_{i}")
    #             with pos_cols[1]:
    #                 y_pos = st.number_input(f"Y Position (m) - Body {i+1}", 
    #                                     value=float(lineSys["bodPos_init"][i][1]) if i < len(lineSys["bodPos_init"]) else 0.0,
    #                                     key=f"y_pos_body_{i}")
    #             with pos_cols[2]:
    #                 z_pos = st.number_input(f"Z Position (m) - Body {i+1}", 
    #                                     value=float(lineSys["bodPos_init"][i][2]) if i < len(lineSys["bodPos_init"]) else 0.0,
    #                                     key=f"z_pos_body_{i}")
                    
    #             st.number_input("Number of Fairleads", value=0, key=f"fairlead_count_{i}")
                

Lines = []

for i in range(lineSys["nAnchorLine"]):
    # Create a fresh template for each iteration
    line = {
        "lineConfig": None,
        "lineTypeId": None,
        "lineType": None,
        "nodes": [],
        "vec4nodes": [],
        "Hdistance": [],
        "Vdistance": [],
        "Length": [],
        "ShapeLoc": [],
        "zRotMat": [],
        "shapeGlobal": []
    }
    
    line["lineConfig"] = "anchorLine"
    line["lineTypeId"] = lineSys["anchorLineType"][i]
    
    # Make a deep copy of the line type
    line["lineType"] = copy.deepcopy(lineTypes["lineType"][line["lineTypeId"]])
    
    # Convert to numpy arrays first, then do the indexing
    anchor_pos = np.array(lineSys["anchorPos_init"])
    #print(anchor_pos)
    fairlead_pos = np.array(lineSys["fairleadPos_init"])
    iAnchor       = lineSys["anchorLinePair"][i][0]
    iFairlead     = lineSys["anchorLinePair"][i][1]
    #print(iAnchor, iFairlead)
    line["nodes"] = np.array([anchor_pos[:,iAnchor], fairlead_pos[:,iFairlead]])
    
    line["vec4nodes"] = line["nodes"][0,:] - line["nodes"][1,:]
    line["Hdistance"] = np.sqrt(np.sum(line["vec4nodes"][0:2]**2))
    line["Vdistance"] = np.abs(line["vec4nodes"][2])
    line["Length"] = line["lineType"]["length"]

    # Create cable instance
    AlineInstance = Cable()
    
    # Make touchDownSeg 0-indexed only for the cable calculation
    # (This avoids modifying the original value)
    # original_touchdown = line["lineType"]["touchDownSeg"]
    #line["lineType"]["touchDownSeg"] = original_touchdown - 1
    
    AlineInstance.json2Cat(line["lineType"])
    AlineInstance.shapeCal(1, line["Hdistance"])

    # Store the shape location
    line["ShapeLoc"] = AlineInstance.shape_loc
    
    print(line["vec4nodes"])
    # Create rotation matrix
    line["zRotMat"] = np.array([
        [line["vec4nodes"][0]/line["Hdistance"], -line["vec4nodes"][1]/line["Hdistance"], 0],
        [line["vec4nodes"][1]/line["Hdistance"], line["vec4nodes"][0]/line["Hdistance"], 0],
        [0, 0, 1]
    ])
    
    # Reshape anchor node for proper matrix addition
    node_offset = line["nodes"][1,:].reshape(3, 1)  # Make it a column vector (3x1)
    
    # Calculate global shape
    line["shapeGlobal"] = line["zRotMat"] @ line["ShapeLoc"] + node_offset
    
    Lines.append(line)

for i in range(lineSys["nSharedLine"]):
    line = {
        "lineConfig": None,
        "lineTypeId": None,
        "lineType": None,
        "nodes": [],
        "vec4nodes": [],
        "Hdistance": [],
        "Vdistance": [],
        "Length": [],
        "ShapeLoc": [],
        "zRotMat": [],
        "shapeGlobal": []
    }

    line["lineConfig"] = "sharedLine"
    line["lineTypeId"] = lineSys["sharedLineType"][i]

    line["lineType"] = copy.deepcopy(lineTypes["lineType"][line["lineTypeId"]]) 
    
    iFairlead1 = lineSys["sharedLinePair"][i][0]
    iFairlead2 = lineSys["sharedLinePair"][i][1]

    line["nodes"] = np.array([fairlead_pos[:,iFairlead1], fairlead_pos[:,iFairlead2]])
    line["vec4nodes"] = line["nodes"][0,:] - line["nodes"][1,:]
    line["Hdistance"] = np.sqrt(np.sum(line["vec4nodes"][0:2]**2))
    line["Vdistance"] = np.abs(line["vec4nodes"][2])
    line["Length"] = line["lineType"]["length"]

    # Create cable instance
    SlineInstance = Cable()
    SlineInstance.json2Cat(line["lineType"])
    SlineInstance.shapeCal(2, line["Hdistance"])

    # Store the shape location
    line["ShapeLoc"] = SlineInstance.shape_loc

    # Create rotation matrix
    line["zRotMat"] = np.array([
        [line["vec4nodes"][0]/line["Hdistance"], -line["vec4nodes"][1]/line["Hdistance"], 0],
        [line["vec4nodes"][1]/line["Hdistance"], line["vec4nodes"][0]/line["Hdistance"], 0],
        [0, 0, 1]
    ])

    # Reshape anchor node for proper matrix addition
    node_offset = line["nodes"][1,:].reshape(3, 1)  # Make it a column vector (3x1)
    
    # Calculate global shape
    line["shapeGlobal"] = line["zRotMat"] @ line["ShapeLoc"] + node_offset
    
    Lines.append(line)

    

with st.expander("Line Config"):
    st.json(Lines)  


fig = go.Figure()
for i, line in enumerate(Lines):
    fig.add_trace(go.Scatter3d(
        x=line["shapeGlobal"][0,:],
        y=line["shapeGlobal"][1,:],
        z=line["shapeGlobal"][2,:],
        
        mode='lines',
        name=line["lineConfig"]+f" {i+1}",
        line=dict(color='black', width=2)
    ))
fig.update_layout(
scene=dict(
    aspectmode='data',  # This makes all axes equal scale
    # You can also explicitly set aspectratio if needed:
    # aspectratio=dict(x=1, y=1, z=1)
    )
)
st.plotly_chart(fig, use_container_width=True)


# Add detailed tables for each line
# st.subheader("Detailed Line Information")
# for i, line in enumerate(Lines):
#     with st.expander(f"{line['lineConfig']} {i+1}"):
#         # Create summary info
#         st.write("##### Line Summary")
#         summary_data = {
#             "Property": ["Line Type", "Line Type ID", "Length", "Horizontal Distance", "Vertical Distance"],
#             "Value": [
#                 line["lineConfig"],
#                 line["lineTypeId"] + 1,  # Convert back to 1-indexed for display
#                 f"{line['Length']:.2f} m",
#                 f"{line['Hdistance']:.2f} m",
#                 f"{line['Vdistance']:.2f} m"
#             ]
#         }
#         st.table(pd.DataFrame(summary_data))
        
#         # Create node info
#         st.write("##### Node Positions")
        
#         # Display the end nodes first (start and end points)
#         node_data = {
#             "Node": ["Start (Anchor)", "End (Fairlead)"],
#             "X (m)": [line["nodes"][0,0], line["nodes"][1,0]],
#             "Y (m)": [line["nodes"][0,1], line["nodes"][1,1]],
#             "Z (m)": [line["nodes"][0,2], line["nodes"][1,2]]
#         }
#         st.table(pd.DataFrame(node_data))


# ----------------------------------------------------------------
# calculate the line shape

# AlineInstance = Cable();
# AlineInstance.json2Cat(lineTypes["lineType"][lineSys["anchorLineType"][0]])
# # print(AlineInstance) #--> set 4 debug
# AlineInstance.shapeCal(1)

# AlineShapeLoc = AlineInstance.shape_loc

# fig = go.Figure()
# fig.add_trace(go.Scatter3d(
#     x=AlineShapeLoc[0,:],
#     y=AlineShapeLoc[1,:],
#     z=AlineShapeLoc[2,:],
#     mode='lines',
#     name='Anchor Line Shape',
#     line=dict(color='blue', width=5)
# ))

# # Update layout
# fig.update_layout(
#     title="Anchor Line Configuration",
#     scene=dict(
#         xaxis_title="X Position (m)",
#         yaxis_title="Y Position (m)",
#         zaxis_title="Z Position (m)",
#     ),
#     width=800,
#     height=600
# )

# # Display the plot in Streamlit
# st.plotly_chart(fig, use_container_width=True)

# SlineInstance = Cable();
# SlineInstance.json2Cat(lineTypes["lineType"][lineSys["sharedLineType"][0]])
# # print(SlineInstance) #--> set 4 debug
# # print(SlineInstance.HH)
# # print(SlineInstance.s)
# SlineInstance.shapeCal(2)

# SlineShapeLoc = SlineInstance.shape_loc

# fig = go.Figure()
# fig.add_trace(go.Scatter3d(
#     x=SlineShapeLoc[0,:],
#     y=SlineShapeLoc[1,:],
#     z=SlineShapeLoc[2,:],
#     mode='lines',
#     name='Shared Line Shape',
#     line=dict(color='red', width=5)
# ))

# # Update layout
# fig.update_layout(
#     title="Shared Line Configuration",
#     scene=dict(
#         xaxis_title="X Position (m)",
#         yaxis_title="Y Position (m)",
#         zaxis_title="Z Position (m)"
    
#     ),
#     width=800,
#     height=600
# )

# # Display the plot in Streamlit
# st.plotly_chart(fig, use_container_width=True)

# ----------------------------------------------------------------
#