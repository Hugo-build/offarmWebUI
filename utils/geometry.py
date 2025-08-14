# geometry.py
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple




def rotEular3D(angles: Tuple[float, float, float]) -> np.ndarray:
    """
    Create 3D rotation matrix from Euler angles (in radians)
    angles: (roll, pitch, yaw)
    """
    roll, pitch, yaw = angles
    
    # Roll rotation
    Rx = np.array([[1, 0, 0],
                   [0, np.cos(roll), -np.sin(roll)],
                   [0, np.sin(roll), np.cos(roll)]])
    
    # Pitch rotation
    Ry = np.array([[np.cos(pitch), 0, np.sin(pitch)],
                   [0, 1, 0],
                   [-np.sin(pitch), 0, np.cos(pitch)]])
    
    # Yaw rotation
    Rz = np.array([[np.cos(yaw), -np.sin(yaw), 0],
                   [np.sin(yaw), np.cos(yaw), 0],
                   [0, 0, 1]])
    
    # Combined rotation matrix
    return Rz @ Ry @ Rx





@dataclass
class GeometricMesh:
    xx_mesh: np.ndarray
    yy_mesh: np.ndarray
    zz_mesh: np.ndarray
    
    def get_original_shape(self):
        return self.xx_mesh.shape
    
    def transform(self, T: np.ndarray) -> None:
        """Apply transformation matrix to the mesh coordinates"""
        # Store original shape
        original_shape = self.get_original_shape()
        
        # Flatten and stack coordinates into (3, N) array
        coords = np.vstack([
            self.xx_mesh.flatten(),
            self.yy_mesh.flatten(),
            self.zz_mesh.flatten()
        ])
        
        # Apply transformation
        transformed_coords = T @ coords
        
        # Reshape back to original dimensions
        self.xx_mesh = transformed_coords[0].reshape(original_shape)
        self.yy_mesh = transformed_coords[1].reshape(original_shape)
        self.zz_mesh = transformed_coords[2].reshape(original_shape)

@dataclass
class GeometricComponent:
    name: str
    mesh: GeometricMesh
    type: str
    color: str = '#0597a4'
    opacity: float = 1.0

class VesselGeometry:
    def __init__(self):
        self.components: List[GeometricComponent] = []
        
    def add_component(self, component: GeometricComponent):
        self.components.append(component)
        
    def translate(self, motion: Tuple[float, float, float]):
        for component in self.components:
            component.mesh.xx_mesh += motion[0]
            component.mesh.yy_mesh += motion[1]
            component.mesh.zz_mesh += motion[2]
        return self.components
    
    def rotate(self, rotation: Tuple[float, float, float]):
        """
        Rotate all components using Euler angles
        rotation: (roll, pitch, yaw) in radians
        """
        # Get rotation matrix
        T = rotEular3D(rotation)
        
        # Apply rotation to each component
        for component in self.components:
            component.mesh.transform(T)
        return self.components
    
    

    
    