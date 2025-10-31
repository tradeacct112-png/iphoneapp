# SpikeTrade - Sophisticated Spike Trading Application

## Overview
SpikeTrade is a machine learning-powered trading signal analysis system designed to identify and act on market momentum opportunities. It features intelligent spike filtering with a standard deviation-based cooldown override to prevent over-trading on single market events. The system includes a separate market scanner for real-time discovery of new momentum stocks and a warning system for detecting potential stock declines. SpikeTrade aims to provide a robust, configurable, and ML-enhanced solution for advanced spike trading.

## User Preferences
- Conservative approach to spike filtering (avoid false positives)
- Comprehensive logging for debugging and analysis
- Configuration-driven behavior (avoid hard-coded values)
- Machine learning enhanced when training data available

## System Architecture
SpikeTrade is built around a modular architecture with core components for configuration, spike analysis, and trading.

### UI/UX Decisions
- **GUI-driven interaction**: The main trading application and market scanner utilize desktop GUIs for user interaction.
- **Real-time feedback**: Settings changes, scan results, and notifications are designed for immediate user feedback.
- **Grouped Configuration**: Parameters are logically grouped by signal rules in the configuration tab for improved usability.

### Technical Implementations
- **Machine Learning**: Utilizes RandomForest classifiers for spike quality assessment, root spike identification, piggyback classification, and failure prediction.
- **Spike Cooldown Override**: Implements a standard deviation-based mechanism to intelligently filter consecutive spikes, preventing redundant trades from the same market movement.
- **Dynamic Warmup**: `warmup_data_points` can be dynamically updated without reconnection.
- **Optimized Backtesting**: Replaced `df.iterrows()` with `df.itertuples()` for significant backtesting performance gains.
- **Decline Risk Detection**: A warning system uses inverted buy signal logic and negative ROC indicators (Price, RSI, OBV, MFI, Bollinger, %B, VWAP, Volume) to detect potential stock declines.

### Feature Specifications
- **Main Trading App**: Desktop GUI with ML-powered spike detection and analysis.
- **Market Scanner GUI**:
    - Real-time momentum stock detection.
    - Questrade API integration with yfinance fallback.
    - Configurable scanning parameters (price, volume, gain, interval).
    - Desktop notifications and activity logging.
    - Extended hours support (pre-market & after-hours).
- **Intelligent Spike Filtering**:
    - Standard deviation-based cooldown override (`spike_cooldown_stddev_threshold`).
    - Prototypical spike tracking with rolling statistics.
    - Conservative logic requiring a minimum of 5 historical samples.
- **Trend Sequence Analysis**:
    - `Trend Window Manager` analyzes spikes over configurable time windows.
    - Identifies trend direction, root spikes, piggyback phases, and exhaustion/failure patterns.
    - Three ML models (`trend_direction_classifier`, `piggyback_phase_classifier`, `failure_predictor`) for smart signal filtering.
- **Enhanced Notifications**: Sell signals now include comprehensive indicator information.

### System Design Choices
- **Configuration System**: A robust `ConfigValidator` (`src/config_validator.py`) handles parameter validation, type safety, range enforcement, and legacy parameter migration.
- **Spike Analysis Engine**: The `SpikeAnalyzer` (`src/spike_analyzer.py`) integrates `SpikeQualityGate` for intelligent filtering and various ML models for comprehensive spike understanding.
- **Modular Components**: The system is broken down into distinct components like `QuestradeClient`, `AutomaticSpikeLabeler`, and `TradeTracker` for maintainability and scalability.
- **Replit Environment**: Configured to run in the Replit cloud environment using Python 3.11, `uv` for package management, and VNC Desktop for GUI access.

## External Dependencies
- **Questrade API**: Primary broker integration for real-time market data and trading.
- **yfinance**: Fallback data source for market data when Questrade API is unavailable.
- **uv**: Python package manager for dependency resolution and virtual environment management.
- **VNC Desktop**: Used within Replit for interacting with GUI applications.
- **Python 3.11**: The core programming language environment.

## Replit Setup (Updated: 2025-10-31)

### How to Run in Replit
1. **Market Scanner GUI** (Primary workflow): The app automatically launches `scanner_gui.py` in VNC Desktop mode
   - Access the GUI through the Replit VNC viewer
   - Configure scanning parameters directly in the GUI
   - Start/stop scanning on demand

2. **Main Trading Application**: Run `python main.py` or `python launch.py` manually if needed
   - Also requires VNC Desktop for full GUI functionality
   - Features comprehensive trading signal analysis

### Configuration
- **Workflow**: Configured to run `scanner_gui.py` as VNC application
- **Dependencies**: Managed via `pyproject.toml` and `uv` package manager
- **All dependencies installed and verified** via `python validate.py`

### Project Files
- `scanner_gui.py`: Market scanner GUI (VNC application)
- `main.py`: Main trading application GUI
- `launch.py`: Cross-platform launcher script
- `validate.py`: Dependency validation script
- `src/`: Core modules (market_scanner, questrade_client, spike_analyzer, etc.)
- `pyproject.toml`: Python dependencies
- `.gitignore`: Git ignore rules for Python projects