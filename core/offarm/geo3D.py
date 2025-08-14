import numpy as np

def ZrotWithProj(alpha, beta):
    return np.array([[alpha, -beta, 0],
                     [beta, alpha, 0],
                     [0, 0, 1]])



def rotEular3D(Ang, type='rad'):
    """
    Create 3D rotation matrix from Euler angles
    Args:
        Ang: List/array of 3 angles [phi, theta, psi] (roll, pitch, yaw)
        type: 'rad' for radians or 'deg' for degrees
    Returns:
        T: 3x3 rotation matrix
    """
    # Convert to radians if angles are in degrees
    if type == 'deg':
        Ang = np.array(Ang) * np.pi / 180.0
    
    # Extract angles
    phi, theta, psi = Ang
    
    # Create rotation matrix
    T = np.array([
        [np.cos(psi)*np.cos(theta), 
         np.cos(psi)*np.sin(theta)*np.sin(phi) - np.sin(psi)*np.cos(phi),
         np.cos(psi)*np.sin(theta)*np.cos(phi) + np.sin(psi)*np.sin(phi)],
        
        [np.sin(psi)*np.cos(theta),
         np.sin(psi)*np.sin(theta)*np.sin(phi) + np.cos(psi)*np.cos(phi),
         np.sin(psi)*np.sin(theta)*np.cos(phi) - np.cos(psi)*np.sin(phi)],
        
        [-np.sin(theta),
         np.cos(theta)*np.sin(phi),
         np.cos(theta)*np.cos(phi)]
    ])
    
    return T