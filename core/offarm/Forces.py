
#%% =============================================================================
#                               Import necessary modules
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any
import json
import params
import numpy as np
from numba import jit


from Cable import FQSmoor




#%% =============================================================================
#                               Timeit decorator
def timer(fn):
    import time
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        end = time.perf_counter()
        print(f"[TIME] {fn.__name__}: {end - start:.6e} s")
        return result
    return wrapper

def debug_call(fn):
    def wrapper(*args, **kwargs):
        print(f"[DEBUG] Calling {fn.__name__} with args={args[1:]}, kwargs={kwargs}")
        result = fn(*args, **kwargs)
        print(f"[DEBUG] Result: {result}")
        return result
    return wrapper

def check_shape(expected_shape):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            result = fn(*args, **kwargs)
            if hasattr(result, 'shape') and result.shape != expected_shape:
                raise ValueError(f"Expected shape {expected_shape}, got {result.shape}")
            return result
        return wrapper
    return decorator

def disabled_if(condition):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            if condition():
                return 0  # or np.zeros(...)
            return fn(*args, **kwargs)
        return wrapper
    return decorator




    


#%% =============================================================================
#                                 Forces Library
class BaseForce(ABC):
    @abstractmethod
    def __call__(self, *args: Any, **kwds: Any) -> Any:
        return super().__call__(*args, **kwds)
    

class HarmonicForce(BaseForce):
    def __init__(self, amplitude, omega, phase=0):
        self.amplitude = amplitude
        self.omega = omega
        self.phase = phase

    def __call__(self, t, x):
        return self.amplitude * np.sin(self.omega * t + self.phase)


class irregWaveForceNB(BaseForce):
    def __init__(self, wave):
        self.wave = wave
    
    def __call__(self, t, x):
        pass


class CurrentForce(BaseForce):
    def __init__(self,floatBody,current):
        self.floatBody = floatBody
        self.current = current
        self.rho = 1025
        self.g = 9.81

    def current_profile(self, z, vel, zlevel):
        """
        Calculate current velocity profile based on depth.
        Translates the MATLAB currentProfile function.
        
        Args:
            z: Depth values (negative below surface)
            vel: List of current velocities at different levels
            zlevel: List of depth levels corresponding to velocities
            
        Returns:
            Current velocity at each depth point
        """
        u = np.zeros_like(z)
        
        # Handle case where z is above the first level
        mask_above = z > zlevel[0]
        u[mask_above] = vel[0]
        
        # Interpolate between levels
        for i in range(len(zlevel) - 1):
            mask = (z <= zlevel[i]) & (z > zlevel[i + 1])
            if np.any(mask):
                # Linear interpolation
                slope = (vel[i] - vel[i + 1]) / (zlevel[i] - zlevel[i + 1])
                u[mask] = slope * (z[mask] - zlevel[i]) + vel[i]
        
        # Handle case where z is below the last level
        mask_below = z <= zlevel[-1]
        u[mask_below] = vel[-1]
        
        return u

    def __call__(self, t, x):
        nbod = len(self.floatBody)
        ndof = len(x) // 2
        F = np.zeros(ndof)

        print(F)

        # Current direction vector
        current_dir = np.array([
            np.cos(np.deg2rad(self.current.propDir)),
            np.sin(np.deg2rad(self.current.propDir)),
            0.0
        ])

        for ibod, body in enumerate(self.floatBody):
            # Update node positions with current displacement
            # Assuming 6 DOF per body: [x, y, z, rx, ry, rz]
            displacement = x[6*ibod:6*ibod+3]
            updated_positions = body.attachNodePos_init.copy();
            updated_positions[:3,:] += displacement.reshape(3,1)

            # Calculate current velocity profile at node depths
            Uc = (self.current.wakeRatio * 
                  self.current_profile(updated_positions[2, :], 
                                     self.current.vel, 
                                     self.current.zlevel))
            #print(Uc)
            # Calculate relative velocity
            current_velocity_3d = current_dir.reshape(3, 1) * Uc.reshape(1, -1)
            body_velocity = x[ndof + 6*ibod:ndof + 6*ibod + 3].reshape(3, 1)
            Urel = current_velocity_3d - body_velocity
            #print(Urel)
            F_thisBody = np.zeros(3)

            if hasattr(body, "type2node_L") and "cylinder" in body.type2node_L:
                cyl_start = body.type2node_L["cylinder"]
                cyl_end   = body.type2node_R["cylinder"]
                cyl_nodes = np.arange(cyl_start, cyl_end + 1)

                # calculate normal velocity (perpendicular to cylinder axis)
                Urel_cyl = Urel[:, cyl_nodes]
                node_vec_cyl = body.attachNodeVec[:, cyl_nodes]

                # Remove component parallel to cylinder axis
                parallel_component = np.sum(Urel_cyl * node_vec_cyl, axis=0)
                Un = Urel_cyl - parallel_component * node_vec_cyl
                print(Un)
                # Calculate magnitude
                Un_mod = np.sqrt(np.sum(Un**2, axis=0))

                # Calculate drag force: F = 0.5 * rho * Cd * A * |U|² * U_unit
                drag_coeff = (0.5 * self.rho * 
                            body.attachNodeCd[cyl_nodes] * 
                            body.attachNodeArea[cyl_nodes])
                
                F_cyl = Un * (Un_mod * drag_coeff).reshape(1, -1)
                F_thisBody += np.sum(F_cyl, axis=1)
            
            # Handle net elements
            if hasattr(body, 'type2node_L') and 'net' in body.type2node_L:
                net_start = body.type2node_L['net']
                net_end = body.type2node_R['net']
                net_nodes = slice(net_start, net_end + 1)
                
                # For nets, use full relative velocity (no normal component calculation)
                Ud = Urel[:, net_nodes]
                Ud_mod = np.sqrt(np.sum(Ud**2, axis=0))
                
                # Calculate drag force
                drag_coeff = (0.5 * self.rho * 
                            body.attachNodeCd[net_nodes] * 
                            body.attachNodeArea[net_nodes])
                
                F_net = Ud * (Ud_mod * drag_coeff).reshape(1, -1)
                F_thisBody += np.sum(F_net, axis=1)
            
            # Assign forces to global force vector
            F[6*ibod:6*ibod+3] = F_thisBody  
        return F


class dragForceNB(BaseForce):
    """
    N-Body drag force calculation for multiple ocean structures.
    """
    def __init__(self,Elsys,current,wave, rho=1025, g=9.81):
        self.wave = wave
        self.current = current
        self.Elsys = Elsys
        self.rho = rho
        self.g = g
    
    def currentProfile(self, z, vel, zlevel):
        # Implement current profile calculation
        # This is a placeholder - you'll need to implement the actual current profile logic
        return np.ones_like(z) * vel

    def netHydroVar(self, cosTheta, Sn, flag):
        # Implement net hydrodynamic variables calculation
        # This is a placeholder - you'll need to implement the actual calculation
        Cd = np.ones_like(cosTheta)  # Replace with actual calculation
        Cl = np.zeros_like(cosTheta)  # Replace with actual calculation
        return Cd, Cl
    
    def __call__(self, t, x):
        ndof = len(x) // 2
        F = np.zeros(ndof)

        # Update all attachNodes' global position in the system
        attachNodePos = self.Elsys.attachNodePos_globInit.copy()
        for ibod in range(self.Elsys.nbod):
            idx_start = self.Elsys.Els2bod[ibod, 0]
            idx_end = self.Elsys.Els2bod[ibod, 1]
            dof_indices = self.Elsys.bod2DoF_Tran[ibod, :]
            attachNodePos[:3, idx_start:idx_end+1] += x[dof_indices].reshape(3, -1)

        # Calculate current velocities
        Uc = self.currentProfile(attachNodePos[2, :], self.current.vel, self.current.zlevel)
 
        # Calculate wave-induced velocities
        omegaZa = (self.wave.omegaCal * self.wave.ZaCal).T
        omegat_Kxy_phase = (-self.wave.omegaCal * t + 
                           np.vstack([self.wave.kXCal, self.wave.kYCal]) @ 
                           attachNodePos[:2, :] + self.wave.phaseCal)
        
        eKz = np.exp(self.wave.k.reshape(-1, 1) * attachNodePos[2:3, :])
        
        Uwave_XY = omegaZa @ (np.sin(omegat_Kxy_phase) * eKz)
        Uwave_Z = omegaZa @ (np.cos(omegat_Kxy_phase) * eKz)

        # Calculate fluid velocities
        current_dir = np.array([
            [np.cos(np.deg2rad(self.current.propDir))],
            [np.sin(np.deg2rad(self.current.propDir))],
            [0]
        ])
        wave_dir = np.array([
            [np.cos(np.deg2rad(self.wave.propDir))],
            [np.sin(np.deg2rad(self.wave.propDir))],
            [0]
        ])

        Ufluid = (current_dir @ Uc.reshape(1, -1) + 
                 np.vstack([wave_dir[:2] @ Uwave_XY, Uwave_Z]))

        # Calculate relative velocities
        Urel = Ufluid.copy()
        for ibod in range(self.Elsys.nbod):
            idx_start = self.Elsys.Els2bod[ibod, 0]
            idx_end = self.Elsys.Els2bod[ibod, 1]
            dof_indices = self.Elsys.bod2DoF_Tran[ibod, :]
            Urel[:, idx_start:idx_end+1] = (Ufluid[:, idx_start:idx_end+1] * 
                                          self.current.wakeRatio - 
                                          x[ndof + dof_indices].reshape(3, -1))

        # Calculate forces for cylindrical elements
        Un = (Urel[:, self.Elsys.Index_cylType] - 
             np.sum(Urel[:, self.Elsys.Index_cylType] * 
                   self.Elsys.attachNodeVec[:, self.Elsys.Index_cylType], axis=0) * 
             self.Elsys.attachNodeVec[:, self.Elsys.Index_cylType])
        
        Un_mod = np.sqrt(np.sum(Un**2, axis=0))

        # Calculate forces for net elements
        Ud = Urel[:, self.Elsys.Index_netType]
        Ud_mod = np.sqrt(np.sum(Ud**2, axis=0))
        ed = np.divide(Ud, Ud_mod, out=np.zeros_like(Ud), where=Ud_mod != 0)

        cosTheta = np.sum(ed * self.Elsys.attachNodeVec[:, self.Elsys.Index_netType], axis=0)
        Cd, Cl = self.netHydroVar(cosTheta, 0.162, 1)

        # Combine forces
        Ucal = np.zeros((3, self.Elsys.nNodes4nbod))
        Ucal_mod = np.zeros(self.Elsys.nNodes4nbod)

        Ucal[:, self.Elsys.Index_cylType] = Un
        Ucal_mod[self.Elsys.Index_cylType] = Un_mod
        Ucal[:, self.Elsys.Index_netType] = Ud
        Ucal_mod[self.Elsys.Index_netType] = Ud_mod

        self.Elsys.attachNodeCd[self.Elsys.Index_netType] = Cd

        UUmod = Ucal_mod * Ucal
        halvRhoCddA = 0.5 * self.rho * self.Elsys.attachNodeCd * self.Elsys.attachNodeArea
        F_allEls = UUmod * halvRhoCddA
        M_allEls = np.cross(self.Elsys.attachNodePos_loc, UUmod, axis=0) * halvRhoCddA

        # Sum forces for each body
        for ibod in range(self.Elsys.nbod):
            idx_start = self.Elsys.Els2bod[ibod, 0]
            idx_end = self.Elsys.Els2bod[ibod, 1]
            
            F_indices = self.Elsys.DoF_Tran[3*ibod:3*(ibod+1)]
            M_indices = self.Elsys.DoF_Rot[3*ibod:3*(ibod+1)]
            
            F[F_indices] = np.sum(F_allEls[:, idx_start:idx_end+1], axis=1)
            F[M_indices] = np.sum(M_allEls[:, idx_start:idx_end+1], axis=1)

        return F



class QSmoorForce(BaseForce):
    def __init__(self, offSys, lineType):
        """Initialize the QSmoor force calculator.
        
        Args:
            offSys: Offshore system containing fairlead and anchor information
            lineType: Dictionary or list of line types with their properties
        """
        self.offSys = offSys
        self.lineType = lineType

    def __call__(self, t, x):
        """Calculate the quasi-static mooring forces.
        
        Args:
            t: Current time (not used in quasi-static calculation)
            x: System state vector [position; velocity]
        
        Returns:
            numpy.ndarray: Force vector for the system
        """
        # Call the FQSmoor function with the current state
        F = FQSmoor(x, self.offSys, self.lineType, None)
        
        # FQSmoor returns a (n,1) shaped array, but we need a flat array
        return F
        

        

class convForceOT(BaseForce):
    def __init__(self):
        pass

    def __call__(self, t, x):
        pass






class pulloutForce(BaseForce):
    def __init__(self, Fcons:np.ndarray, Tramp:float):
        self.Fcons = Fcons
        self.Tramp = Tramp
    
    def __call__(self, t, x):
        if t < self.Tramp:
            return self.Fcons/self.Tramp * t
        elif t >= self.Tramp and t <= self.Tcons:
            return self.Fcons
       
class DecayForce(BaseForce):
    def __init__(self, Fcons:np.ndarray, Tcons:float, Tramp:float):
        self.Fcons = Fcons
        self.Tcons = Tcons
        self.Tramp = Tramp
    
    def __call__(self, t, x):
        if t < self.Tramp:
            return self.Fcons/self.Tramp * t
        elif t >= self.Tramp and t <= self.Tcons:
            return self.Fcons
        else:  # t > Tcons
            return 0 * self.Fcons






#%% =============================================================================
#                                 testing
# ------------------------
# Testing harmonic force
if __name__ == "__main__":
    import os
    print(os.getcwd())
    # ----------------------------------------------------------------
    print("-"*70)
    print(" "*20 + "< testing harmonic force: >")
    hf = HarmonicForce(amplitude=1.0, omega=2.0, phase=0.0)
    @timer
    def run_force():
        for _ in range(1):
            result = hf(t=0.25, x=[0])
        print(result)  # Should be sin(2.0 * 0.25) ≈ sin(0.5)

    run_force()


    # ----------------------------------------------------------------
    print("-"*70)
    print(" "*20 + "< testing conversion of waveTrans1st config: >")
 
    currentDict = json.load(open("configsExamples/currentExp.json"))
    current = params.Current(**currentDict)
    floatBodyDict = json.load(open("configsExamples/floatBodyExp.json"))
    if isinstance(floatBodyDict, list):
        floatBody = [params.FloatBody(**body) for body in floatBodyDict]
    else:
        floatBody = [params.FloatBody(**floatBodyDict)]
    
    #print(floatBody)
    Fcurrent = CurrentForce(floatBody=floatBody, current=current)


    x0 = np.zeros(len(floatBody)*6*2)
    @timer
    def run_currrentForce():
        for _ in range(1):
            result = Fcurrent(t=0.25, x=x0)
            print(result)
    run_currrentForce()

    # ----------------------------------------------------------------

