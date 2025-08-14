import numpy as np
import plotly.graph_objects as go
import streamlit as st
import trimesh
from noise import pnoise2


st.subheader("Seabed Conditions 🌘")

depth = st.number_input("Enter the depth of the seabed (m)", value=-100)

# Choose generation method
method = st.selectbox("Choose seabed generation method:", ["Flat", "Sinusoidal", "Perlin Noise"])

# Grid size and scale settings
grid_size = st.slider("Grid size (NxN)", min_value=50, max_value=200, value=100)
scale = st.slider("Scale (affects detail)", min_value=0.05, max_value=1.0, value=0.2)

# Create mesh grid
x = np.linspace(-1000, 1000, grid_size)
y = np.linspace(-1000, 1000, grid_size)
x, y = np.meshgrid(x, y)

# Generate Z (depth)
if method == "Flat":
    z = np.ones_like(x) * depth

elif method == "Sinusoidal":
    z = np.sin(scale * x) * np.cos(scale * y) + depth

elif method == "Perlin Noise":
    z = np.zeros((grid_size, grid_size))
    for i in range(grid_size):
        for j in range(grid_size):
            z[i][j] = pnoise2(i * scale, j * scale, octaves=4) + depth


# Create 3D surface plot for seabed
fig = go.Figure(data=[go.Surface(
    z=z, 
    x=x, 
    y=y, 
    colorscale='gray',
    name='Seabed',  # Add name for legend
    showlegend=True,  # Show in legend
    showscale=True,  # Show the colorbar
)])

# Add a surface of water
fig.add_trace(go.Surface(
    z=np.zeros_like(z), 
    x=x, 
    y=y, 
    opacity=0.5, 
    colorscale='Blues',
    name='Water Surface',  # Add name for legend
    showlegend=True,  # Show in legend
    showscale=False  # Hide the colorbar
))

# Add an uploader to show vessels
uploaded_file = st.file_uploader("Upload a vessel", type=["obj"])
if uploaded_file is not None:
    vesselGeometry = trimesh.load(uploaded_file, file_type="obj")
        
    # Create the 3D visualization
    fig.add_trace(go.Mesh3d(
        x=vesselGeometry.vertices[:, 0],
        y=vesselGeometry.vertices[:, 1],
        z=vesselGeometry.vertices[:, 2],
        i=vesselGeometry.faces[:, 0],
        j=vesselGeometry.faces[:, 1],
        k=vesselGeometry.faces[:, 2],
        opacity=1,
        color='rgb(229, 132, 185)',
        name='Vessel',  # Add name for legend
        showlegend=True  # Show in legend
    ))

fig.update_layout(
    title=f"{method} Seabed", 
    autosize=False,
    margin=dict(l=0, r=0, t=40, b=0),
    scene=dict(
        xaxis_title='X',
        yaxis_title='Y',
        zaxis_title='Depth',
        aspectmode='data',
        aspectratio=dict(x=1, y=1, z=1)
    ),
    showlegend=True,  # Enable legend
    legend=dict(
        yanchor="top",
        y=0.99,
        xanchor="left",
        x=0.01
    )
)

st.plotly_chart(fig, use_container_width=True)
