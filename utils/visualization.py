# visualization.py
from utils.geometry import GeometricMesh, GeometricComponent, VesselGeometry
import numpy as np
import json
from matplotlib.colors import to_rgb
import plotly.graph_objects as go
import streamlit as st
import pyvista as pv
import trimesh

def hex2rgb(hex_color):
    """Convert hex color string to RGB tuple"""
    rgb = to_rgb(hex_color)
    return f'rgb({int(rgb[0]*255)}, {int(rgb[1]*255)}, {int(rgb[2]*255)})'

def create_goSurfComponent(component: GeometricComponent):
    return go.Surface(
        x=component.mesh.xx_mesh,
        y=component.mesh.yy_mesh,
        z=component.mesh.zz_mesh,
        colorscale=[[0, hex2rgb(component.color)], [1, hex2rgb(component.color)]],
        showscale=False,
        opacity=component.opacity,
        name=component.name,
        showlegend=True
    )

def visualize_vessel(vessel: VesselGeometry, fig: go.Figure):
    if fig is None:
        fig = go.Figure()

    for component in vessel.components:
        fig.add_trace(create_goSurfComponent(component))
    
    #Update layout for better visualization
    fig.update_layout(
        scene = dict(
            aspectmode='data',  # This will preserve the aspect ratio
            camera=dict(
                up=dict(x=0, y=0, z=1),
                center=dict(x=0, y=0, z=0),
                eye=dict(x=1.5, y=1.5, z=1.5)
            )
        ),
        showlegend=True
    )
    return fig

def visualize_vessel_pyvista(vessel: VesselGeometry):
    # Create a PyVista plotter
    plotter = pv.Plotter()
    
    # Create a cylinder using PyVista
    for component in vessel.components:
        grid = pv.StructuredGrid(
            component.mesh.xx_mesh,
            component.mesh.yy_mesh,
            component.mesh.zz_mesh
        )
        plotter.add_mesh(grid, 
                         color=component.color,
                         opacity=component.opacity, 
                         label=component.name)
        
        plotter.add_legend()

    # Set up the camera
    plotter.camera_position = 'iso'
    plotter.camera.zoom(1.5)

    return plotter
        



@st.cache_data
def load_json_vesselMesh(jsonFilePath) -> VesselGeometry:
    # Load the json data
    data = json.load(jsonFilePath)
    
    # Create a new VesselGeometry instance
    vessel = VesselGeometry()
    
    # process each component in the json data
    for compData in data['components']:
        # Convert the lists back to numpy arrays
        xx_mesh = np.array(compData['mesh']['xx_mesh'])
        yy_mesh = np.array(compData['mesh']['yy_mesh'])
        zz_mesh = np.array(compData['mesh']['zz_mesh'])
        
        # Create a GeometricMesh instance
        mesh = GeometricMesh(xx_mesh, yy_mesh, zz_mesh)

        # Based on the GeometricMesh instance, create a GeometricComponent instance
        componnet = GeometricComponent(
            compData['name'], 
            mesh = mesh,
            color = compData['color'],
            opacity = compData['opacity'],
            type = compData['type']
        )
        
        # Add the GeometricComponent instance to the VesselGeometry instance
        vessel.add_component(componnet)
        
    # Return the VesselGeometry instance
    return vessel

def visualize_obj(obj_path):
    # Load the OBJ file using trimesh
    mesh = trimesh.load(obj_path)
    
    # Create the 3D visualization
    fig = go.Figure(data=[
        go.Mesh3d(
            x=mesh.vertices[:, 0],
            y=mesh.vertices[:, 1],
            z=mesh.vertices[:, 2],
            i=mesh.faces[:, 0],
            j=mesh.faces[:, 1],
            k=mesh.faces[:, 2],
            opacity=0.5,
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
    
    fig.show()