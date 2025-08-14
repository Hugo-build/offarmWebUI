# OffarmWebUI

A web-based user interface for offshore farm simulation and analysis. This tool provides a comprehensive platform for modeling and simulating offshore aquaculture systems.

The current simulator at practice is my original MATLAB implementation for research purpose: [OFFarmLab](https://github.com/Hugo-build/OFFarmLab.git)

The framework has been initialized to run multi-simulations (static analysis or dynamic analysis) to perform Monte-Carlo evaluations. The random samples are used for construct machine learning based surrogate models for efficient data analysis.
The relevant paperwork is under review. More detailed documentation and project file will be provided later.

## Overview

![Workflow Overview](static/images/Home_workFLow.png)

OffarmWebUI is a web application that allows users to:
- Configure and visualize offshore aquaculture systems
- Set up environmental conditions
- Define line types and mooring systems
- Run simulations
- Analyze and visualize results

## Features

### 1. Vessel Visualization
![Vessel Visualization](static/screenshots/vesselViz.png)
Interactive 3D visualization of vessel and cage geometries with real-time manipulation capabilities.

### 2. Line Type Configuration
![Line Type Creation](static/screenshots/lineTypeCreate.png)
Define and customize different types of lines and mooring systems with detailed parameters.

### 3. Mooring System Configuration
![Mooring config](static/screenshots/mooringConfig.png)

### 4. Variable Sampling
![Variable Sampling](static/screenshots/varSamp.png)
Advanced sampling interface for parameter exploration and sensitivity analysis.

### 5. Simulation Runner
![Simulation Interface](static/screenshots/runSim.png)
Comprehensive simulation interface with real-time monitoring and control.

## Project Structure

```
offarmWebUI/
├── app.py              # Main application entry point
├── core/              # Core simulation engine
├── pages/             # Web UI pages and components
├── static/            # Static assets (CSS, images, etc.)
├── templates/         # JSON templates for configurations
├── usr0/             # User-specific configurations
└── utils/            # Utility functions and helpers
```

## Installation

1. Clone the repository:
```bash
git clone [repository-url]
cd offarmWebUI
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage
The project uses [streamlit](https://streamlit.io/) framwork to achieve a modern web-app style, with focus on data visualization and interaction.
1. Start the application:
```bash
streamlit run app.py
```
This will open your web browser and navigate to:


## Configuration

The application uses several configuration files located in the `configs/` directory:
- `current.json`: Current environmental settings
- `irregWave.json`: Irregular wave parameters
- `varSys.json`: System variables
- `vessels.json`: Vessel configurations

## Development

The project follows a modular structure:
- `core/`: Contains the simulation engine and physics calculations
- `pages/`: Web UI components and pages
- `utils/`: Helper functions and visualization tools

## License
## Contributing
## Contact


