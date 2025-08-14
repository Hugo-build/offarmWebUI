import numpy as np
from scipy.special import gamma

def wave_spectrum(spec_type, par, w, plot_flag=False):
    """
    Function to evaluate different types of wave spectra.
    
    Parameters:
        spec_type (int): Spectrum type (1-8)
        par (list): Spectrum parameters
        w (np.ndarray): Column vector of wave frequencies [rad/s]
        plot_flag (bool): True to plot the spectrum, False for no plot
    
    Returns:
        np.ndarray: Column vector of wave spectrum values [m^2 s]
        
    Spectrum Types and Parameters:
        1: Bretschneitder (p1=A, p2=B)
        2: Pierson-Moskowitz (p1=Vwind20)
        3: ITTC-Modified Pierson-Moskowitz (p1=Hs, p2=T0)
        4: ITTC-Modified Pierson-Moskowitz (p1=Hs, p2=T1)
        5: ITTC-Modified Pierson-Moskowitz (p1=Hs, p2=Tz)
        6: JONSWAP (p1=Vwind10, p2=Fetch)
        7: JONSWAP (p1=Hs, p2=w0, p3=gamma)
        8: Torsethaugen (p1=Hs, p2=w0)
    """
    
    # Ensure w is a column vector
    w = np.asarray(w).reshape(-1, 1)
    s = np.zeros_like(w)
    
    if spec_type == 1:  # Bretschneitder
        A, B = par[0], par[1]
        s = A * w**(-5) * np.exp(-B / (w**4))
        title_str = 'Bretschneitder Spectrum'
        l1_str = f'A={A} [m^2 s^-4], B={B} [s^-4]'
        
    elif spec_type == 2:  # Pierson-Moskowitz
        vwind20 = par[0]
        A = 8.1e-3 * 9.81**2
        B = 0.74 * (9.81/vwind20)**4
        s = A * w**(-5) * np.exp(-B / (w**4))
        title_str = 'Pierson-Moskowitz Spectrum'
        l1_str = f'Vwind @20m ASL = {vwind20} [m/s]'
        
    elif spec_type == 3:  # ITTC-Modified Pierson-Moskowitz (Hs,T0)
        Hs, T0 = par[0], par[1]
        A = 487 * Hs**2 / T0**4
        B = 1949 / T0**4
        s = A * w**(-5) * np.exp(-B / (w**4))
        title_str = 'ITTC-Modified Pierson-Moskowitz Spectrum'
        l1_str = f'Hs = {Hs} [m], T0 = {T0} [s]'

    elif spec_type == 4:  # ITTC-Modified Pierson-Moskowitz (Hs,T1)
        Hs, T1 = par[0], par[1]
        A = 173 * Hs**2 / T1**4
        B = 691 / T1**4
        s = A * w**(-5) * np.exp(-B / (w**4))
        title_str = 'ITTC-Modified Pierson-Moskowitz Spectrum'
        l1_str = f'Hs = {Hs} [m], T1 = {T1} [s]'

    elif spec_type == 5:  # ITTC-Modified Pierson-Moskowitz (Hs,Tz)
        Hs, Tz = par[0], par[1]
        A = 123 * Hs**2 / Tz**4
        B = 495 / Tz**4
        s = A * w**(-5) * np.exp(-B / (w**4))
        title_str = 'ITTC-Modified Pierson-Moskowitz Spectrum'
        l1_str = f'Hs = {Hs} [m], Tz = {Tz} [s]'

    elif spec_type == 6:  # JONSWAP (Vwind10,Fetch)
        Vw10, fetch = par[0], par[1]
        g = 9.81
        xtilde = g * fetch / (Vw10**2)
        f0 = 3.5 * (g/Vw10) * xtilde**(-0.33)
        w0 = 2 * np.pi * f0
        alpha = 0.076 * xtilde**(-0.22)
        
        sigma = np.where(w < w0, 0.07, 0.09)
        S1 = alpha * g**2 * (w**-5) * np.exp(-(5/4) * (w0/w)**4)
        S2 = 3.3**(np.exp(-(w-w0)**2 / (2*(sigma*w0)**2)))
        s = S1 * S2
        
        title_str = 'JONSWAP Spectrum'
        l1_str = f'Vwind @10m ASL = {Vw10} [m/s], Fetch = {fetch/1000} [km]'

    elif spec_type == 7:  # JONSWAP (gamma,Hs,w0)
        Hs, w0, gamma = par[0], 2*np.pi/par[1], par[2]
        g = 9.81
        alpha = 0.2 * Hs**2 * w0**4 / g**2

        # DNV recommended values when gamma is unknown or outside range
        if gamma < 1 or gamma > 7:
            if gamma != 0:
                print('Warning: gamma value in wave_spectrum function outside validity range, using DNV formula')
            k = 2 * np.pi / (w0 * np.sqrt(Hs))
            if k <= 3.6:
                gamma = 5
            elif k <= 5:
                gamma = np.exp(5.75 - 1.15*k)
            else:  # k > 5
                gamma = 1

        sigma = np.where(w < w0, 0.07, 0.09)
        S1 = alpha * g**2 * (w**-5) * np.exp(-(5/4) * (w0/w)**4)
        S2 = gamma**(np.exp(-(w-w0)**2 / (2*(sigma*w0)**2)))
        # DNV conversion factor
        conv_factor = 1 - 0.287 * np.log(gamma)
        s = conv_factor * S1 * S2
        
        title_str = 'JONSWAP Spectrum'
        l1_str = f'gamma = {gamma} Hs = {Hs} [m], w0 = {w0} [rad/s]'

    elif spec_type == 8:  # Torsethaugen (Hs,w0)
        Hs, w0 = par[0], par[1]
        s = torset_spec(Hs, w0, w.flatten())  # Note: torset_spec needs to be implemented
        title_str = 'Torsethaugen Spectrum'
        l1_str = f'Hs = {Hs} [m], w0 = {w0} [rad/s]'

    else:
        raise ValueError('Wrong spectrum type identifier, SpecType=1,2,..,8')

    # Plot if requested
    if plot_flag:
        import matplotlib.pyplot as plt
        plt.figure()
        plt.plot(w, s, 'r', linewidth=1)
        plt.title(title_str)
        plt.legend([l1_str])
        plt.xlabel('ω [rad/s]')
        plt.ylabel('S(ω) [m^2 s]')
        plt.show()
        
    return s

def torset_spec(Hs, wo, omg):

    """
    Torsethaugen spectrum calculation.
    
    The Torsethaugen spectrum is an empirical two peaked spectrum for swell and 
    developing sea based on experimental data from the North Sea. For small peak
    frequencies, i.e. 0 < wmax <= 0.6 only one peak in the spectrum appears.
    
    Args:
        Hs (float): Significant wave height (m) - mean of the ones third highest waves
        wo (float): Peak frequency (rad/s)
        omg (np.ndarray): Vector of frequencies at which to calculate S
    
    Returns:
        np.ndarray: Vector of power spectral densities (m^2s)
    """
    Tp = 2 * np.pi / wo      # peak period (s)
    f2pii = 2 * np.pi
    fwtp = f2pii / Tp
    Nfrq = len(omg)
    
    # Return zeros if Hs is not positive
    if Hs <= 0:
        return np.zeros_like(omg)
    
    # Parameters
    af, ae, au = 6.6, 2.0, 25
    a10, a1 = 0.7, 0.5
    kg, kg0, kg1 = 35.0, 3.5, 1.0
    r = 0.857
    k0, k00 = 0.5, 3.2
    m0 = 4.0
    b1 = 2.0
    a20, a2, a3 = 0.6, 0.3, 6.0
    s0, s1 = 0.08, 3.0
    b2, b3 = 0.7, 3.0
    sigma_a2 = 2 * 0.07**2
    sigma_b2 = 2 * 0.09**2
    tf = af * Hs**(1/3)
    
    if Tp < tf:
        # Predominant wind sea peak
        tl = ae * (Hs**0.5)
        eps1 = (tf - Tp) / (tf - tl)
        rpw = (1 - a10) * np.exp(-((eps1/a1)**2)) + a10
        hsw = rpw * Hs
        hss = np.sqrt(1 - rpw**2) * Hs
        tpw = Tp
        tps = tf + b1
        sp = (f2pii/9.81) * hsw / (Tp**2)
        gammaw = kg * (1 + kg0 * np.exp(-Hs/kg1)) * (sp**r)
        gammas = 1.0
        
    else:
        # Predominant swell peak
        tu = au
        epsu = (Tp - tf) / (tu - tf)
        rps = (1 - a20) * np.exp(-(epsu/a2)**2) + a20
        hss = rps * Hs
        hsw = np.sqrt(1 - rps**2) * Hs
        tps = Tp
        
    # Common calculations for both cases
    ns = k0 * np.sqrt(Hs) + k00
    ms = m0
    nw = ns
    mw = m0 if Tp < tf else m0 * (1 - b2 * np.exp(-Hs/b3))
    
    # Ensure ms >= 1
    ms = max(1, ms)
    
    # Calculate gamma function arguments
    g_argw = (nw - 1) / mw
    g_args = (ns - 1) / ms
    
    # Calculate g0s and g0w
    if g_args < 0:
        g0s = 1 / ((1/ms) * gamma(g_args) * ((ns/ms)**(-g_args)))
    else:
        g0s = 1 / ((1/ms) * gamma(g_args) / ((ns/ms)**(g_args)))
        
    if g_argw < 0:
        g0w = 1 / ((1/mw) * gamma(g_argw) * ((nw/mw)**(-g_argw)))
    else:
        g0w = 1 / ((1/mw) * gamma(g_argw) / ((nw/mw)**(g_argw)))
    
    # Calculate remaining parameters based on case
    if Tp < tf:
        tpw = Tp
    else:
        s4 = s0 * (1 - np.exp(-Hs/s1))
        tpw = ((g0w * hsw**2)/(16 * s4 * (0.4**nw)))**(1/(nw-1))
        sf = (f2pii/9.81) * Hs / (tf**2)
        gammaw = 1.0
        gamma_f = kg * (1 + kg0 * np.exp(-Hs/kg1)) * sf**r
        gammas = gamma_f * (1 + a3 * epsu)
    
    # Calculate spectral components
    f = omg / f2pii
    
    # Wind sea contribution
    fnw = f * tpw
    in_idx = np.where(fnw < 1)[0][-1] if len(np.where(fnw < 1)[0]) > 0 else 0
    
    ftest1 = np.zeros_like(fnw)
    ftest1[:in_idx+1] = np.exp(-((fnw[:in_idx+1]-1)**2)/sigma_a2)
    ftest1[in_idx+1:] = np.exp(-((fnw[in_idx+1:]-1)**2)/sigma_b2)
    
    gamma_wf = gammaw**ftest1
    gamma_ws_1 = fnw**(-nw)
    gamma_ws_2 = np.exp(-(nw/mw) * fnw**(-mw))
    gamma_ws = gamma_ws_1 * gamma_ws_2
    
    # Calculate normalization factors
    fdenorm_s = (tps * hss**2) / 16
    fdenorm_w = (tpw * hsw**2) / 16
    
    sw = g0w * agammaw * gamma_ws * gamma_wf * fdenorm_w / (2*np.pi)
    
    # Swell contribution
    fns = f * tps
    is_idx = np.where(fns < 1)[0][-1] if len(np.where(fns < 1)[0]) > 0 else 0
    
    ftest2 = np.zeros_like(fns)
    ftest2[:is_idx+1] = np.exp(-((fns[:is_idx+1]-1)**2)/sigma_a2)
    ftest2[is_idx+1:] = np.exp(-((fns[is_idx+1:]-1)**2)/sigma_b2)
    
    gamma_sf = gammas**ftest2
    gamma_ss_1 = fns**(-ns)
    gamma_ss_2 = np.exp(-(ns/ms) * fns**(-ms))
    gamma_ss = gamma_ss_1 * gamma_ss_2
    
    ss = g0s * agammas * gamma_ss * gamma_sf * fdenorm_s / (2*np.pi)
    
    # Total spectrum
    S = sw + ss
    
    # Check for complex values
    if np.any(np.imag(S) != 0):
        print('Torsethaugen spectrum input outside validity range in wave_spectrum, complex output set to zero')
        return np.zeros_like(omg)
    
    return S

def current_profile(z, v, z_range):
    """
    Calculate current profile based on depth.
    
    Args:
        z (np.ndarray): Depth points
        v (list/array): Current velocities [v1, v2]
        z_range (list/array): Depth range [z1, z2]
    
    Returns:
        np.ndarray: Current velocities at specified depths
    """
    u = np.zeros_like(z)
    mask = z <= z_range[0]
    u[mask] = (v[0] - v[1])/(z_range[0] - z_range[1]) * (z[mask] - z_range[0]) + v[0]
    return u


def spec2ts_sine(PSD, w, tspan, seed=None):
    """
    Convert a power spectral density (PSD) to a time series using a cosine method.
    
    Args:
        PSD (np.ndarray): Power spectral density values
        w (np.ndarray): Frequency values in rad/s
        tspan (np.ndarray): Time vector
        seed (int, optional): Random seed for reproducibility
    
    Returns:
        np.ndarray: Time series
    """
    Nt = len(tspan)
    Nw = len(w)
    dw = w[1] - w[0]
    
    # Generate random phases
    if seed is not None:
        np.random.seed(seed)  
    else:
        np.random.seed(None)
    
    # Ensure proper dimensions: epsilon is (Nw,)
    epsilon = 2 * np.pi * np.random.rand(Nw)
    
    # Calculate amplitude vector - ensure it's shape (Nw,)
    amp = np.sqrt(2 * PSD * dw).flatten()
    
    # Reshape w to (Nw,) if needed
    w = w.flatten()
    
    # Reshape tspan to (Nt,) if needed
    tspan = tspan.flatten()
    
    # Vectorized calculation using broadcasting
    # w has shape (Nw,), tspan has shape (Nt,)
    # w[:, np.newaxis] has shape (Nw, 1)
    # tspan[np.newaxis, :] has shape (1, Nt)
    # The resulting time-frequency matrix has shape (Nw, Nt)
    time_freq_matrix = w[:, np.newaxis] * tspan[np.newaxis, :] + epsilon[:, np.newaxis]
    sin_matrix = np.sin(time_freq_matrix)
    
    # Multiply by amplitudes and sum across frequencies (axis 0)
    # amp[:, np.newaxis] has shape (Nw, 1)
    TS = np.sum(amp[:, np.newaxis] * sin_matrix, axis=0)
    
    # Return as column vector (Nt, 1)
    return TS.reshape(-1, 1)





















