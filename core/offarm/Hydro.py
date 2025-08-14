import numpy as np
import json
import plotly.subplots as sp
import plotly.graph_objects as go

def reshape_radiation(data, num_dof):
    """Reshape radiation data into proper matrix form"""
    return np.array(data).reshape(len(data), num_dof*num_dof)

def process_radiation_data(file_path):
    # Load radiation data
    with open(file_path, 'r') as f:
        radiation_data = json.load(f)
    
    # Extract data
    omega = np.array(radiation_data['frequencies'])
    A_omega = np.array(radiation_data['added_mass'])
    B_omega = np.array(radiation_data['damping'])
    
    # Calculate dimensions
    num_omega = len(omega)
    num_dof = 6
    num_ddof = num_dof * num_dof
    
    # Reshape matrices
    A_omega = reshape_radiation(A_omega, num_dof)
    B_omega = reshape_radiation(B_omega, num_dof)
    
    # Calculate period
    period = 2 * np.pi / omega
    
    # Define DoF names
    dof_names = [
        'Surge-Surge', 'Surge-Sway', 'Surge-Heave', 'Surge-Roll', 'Surge-Pitch', 'Surge-Yaw',
        'Sway-Surge', 'Sway-Sway', 'Sway-Heave', 'Sway-Roll', 'Sway-Pitch', 'Sway-Yaw',
        'Heave-Surge', 'Heave-Sway', 'Heave-Heave', 'Heave-Roll', 'Heave-Pitch', 'Heave-Yaw',
        'Roll-Surge', 'Roll-Sway', 'Roll-Heave', 'Roll-Roll', 'Roll-Pitch', 'Roll-Yaw',
        'Pitch-Surge', 'Pitch-Sway', 'Pitch-Heave', 'Pitch-Roll', 'Pitch-Pitch', 'Pitch-Yaw',
        'Yaw-Surge', 'Yaw-Sway', 'Yaw-Heave', 'Yaw-Roll', 'Yaw-Pitch', 'Yaw-Yaw'
    ]
    
    return period, A_omega, B_omega, dof_names, num_dof

def create_radiation_plots(period, A_omega, B_omega, dof_names, num_dof):

    # Create subplots for Added Mass
    fig_A = sp.make_subplots(
        rows=num_dof, cols=num_dof,
        subplot_titles=dof_names,
        shared_xaxes=False,
        shared_yaxes=False
    )
    
    # Create subplots for Damping
    fig_B = sp.make_subplots(
        rows=num_dof, cols=num_dof,
        subplot_titles=dof_names,
        shared_xaxes=False,
        shared_yaxes=False
    )
    
    # Add traces for each subplot
    for i in range(num_dof):
        for j in range(num_dof):
            idx = i * num_dof + j
            
            # Only plot if data exists
            if not np.all(A_omega[:-1, idx] == 0):
                fig_A.add_trace(
                    go.Scatter(x=period, y=A_omega[:, idx], 
                             line=dict(color='red', width=1.2)),
                    row=i+1, col=j+1
                )
            
            if not np.all(B_omega[:-1, idx] == 0):
                fig_B.add_trace(
                    go.Scatter(x=period, y=B_omega[:, idx], 
                             line=dict(color='blue', width=1.2)),
                    row=i+1, col=j+1
                )
    
    # Update layout
    for fig in [fig_A, fig_B]:
        fig.update_layout(
            height=1200,
            width=1200,
            showlegend=False,
            title_text="Added Mass" if fig == fig_A else "Damping"
        )
        fig.update_xaxes(title_text="T [s]")
        fig.update_yaxes(title_text="A(ω)" if fig == fig_A else "B(ω)")
    
    return fig_A, fig_B


"""
------------------------------------------------------------------------------------------
Functions for retardation kernals
------------------------------------------------------------------------------------------
"""
def radiation2retard_w(A_omega, B_omega, omega, enable_plots=False):
    """Convert radiation data to retardation kernel in frequency domain"""
    # Calculate K_omega
    K_omega = (A_omega - A_omega[-1,:]) * 1j + (B_omega - B_omega[-1,:])
    
    # Create finer frequency grid for interpolation
    omega1 = np.linspace(min(omega), max(omega), len(omega)*10)
    
    # Interpolate K_omega to finer grid
    K_omega_real1 = np.zeros((len(omega1), K_omega.shape[1]))
    for i in range(K_omega.shape[1]):
        K_omega_real1[:, i] = np.interp(omega1, omega, np.real(K_omega[:, i]))
    
    if enable_plots:
        fig = go.Figure()
        for i in range(K_omega.shape[1]):
            if not np.all(K_omega_real1[:, i] == 0):
                fig.add_trace(go.Scatter(
                    x=omega1,
                    y=K_omega_real1[:, i],
                    name=f'DoF {i+1}'
                ))
        
        fig.update_layout(
            title="Retardation Kernel in Frequency Domain",
            xaxis_title="ω (rad/s)",
            yaxis_title="K(ω)",
            showlegend=True
        )
        
    return K_omega_real1, omega1

def retard_w2t(K_omega_real, omega, tspan, enable_plots=False):
    """Convert retardation kernel from frequency to time domain"""
    k_t = np.zeros((len(tspan), K_omega_real.shape[1]))
    
    for i in range(K_omega_real.shape[1]):
        for j, t in enumerate(tspan):
            # Numerical integration using trapezoidal rule
            integrand = K_omega_real[:, i] * np.cos(omega * t)
            k_t[j, i] = 2/np.pi * np.trapz(integrand, omega)
    
    if enable_plots:
        fig = go.Figure()
        for i in range(K_omega_real.shape[1]):
            if not np.all(k_t[:, i] == 0):
                fig.add_trace(go.Scatter(
                    x=tspan,
                    y=k_t[:, i],
                    name=f'DoF {i+1}'
                ))
        
        fig.update_layout(
            title="Retardation Kernel in Time Domain",
            xaxis_title="t (s)",
            yaxis_title="k(t)",
            showlegend=True
        )
        
    return k_t, tspan

def retard_t2w(k_t, t, omega_span):
    """Convert retardation kernel from time to frequency domain"""
    K_omega = np.zeros((len(omega_span), k_t.shape[1]), dtype=complex)
    
    for i in range(k_t.shape[1]):
        for j, omega in enumerate(omega_span):
            # Numerical integration using trapezoidal rule
            integrand = k_t[:, i] * np.exp(-1j * omega * t)
            K_omega[j, i] = np.trapz(integrand, t)
    
    return np.real(K_omega), omega_span

# The function being called in app.py, for calculating retardation kernel
def calculate_retardation_kernel(A_omega, B_omega, omega, plot_kt = True, plot_comparison=False):
    """Calculate and compare retardation kernels"""
    # Time span for calculations
    tspan = np.arange(0, 35.1, 0.075)
    
    # Calculate retardation kernel in frequency domain
    K_omega_real1, omega1 = radiation2retard_w(A_omega, B_omega, omega, enable_plots=False)
    # Convert to time domain
    k_t, t = retard_w2t(K_omega_real1, omega1, tspan, enable_plots=False)

    if plot_kt:
        
        # Create k(t) plot with 6x6 subplots
        fig = sp.make_subplots(
            rows=6, cols=6,
            subplot_titles=[f'k(t) {i+1}' for i in range(36)],
            shared_xaxes=False,
            shared_yaxes=False
        )
        
        # Add traces for each subplot
        for i in range(6):
            for j in range(6):
                idx = i * 6 + j
                if not np.all(k_t[:, idx] == 0):
                    fig.add_trace(
                        go.Scatter(
                            x=t,
                            y=k_t[:, idx],
                            line=dict(color='blue', width=1.2),
                            showlegend=False
                        ),
                        row=i+1, col=j+1
                    )
        
        # Update layout
        fig.update_layout(
            height=1200,
            width=1200,
            title_text="Retardation Kernel in Time Domain",
            showlegend=False
        )
        fig.update_xaxes(title_text="t (s)")
        fig.update_yaxes(title_text="k(t)")
        
        return k_t, t, fig
    
    return k_t, t








if __name__ == "__main__":
    period, A_omega, B_omega, dof_names, num_dof = process_radiation_data("temp_radiation.json")
    k_t, t, fig = calculate_retardation_kernel(A_omega, B_omega, period, plot_kt=True, plot_comparison=False)
    print(fig)