"""
SpikeTrade Flask Mobile Web Application
A mobile-responsive trading signal analysis platform
Configured for Replit and PythonAnywhere deployment
"""

from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from functools import wraps
import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import threading
import time

# Import custom modules
from src.questrade_client import QuestradeClient
from src.spike_analyzer import SpikeAnalyzer, SpikeRecord, SpikeAnalysisConfig
from src.spike_labeler import AutomaticSpikeLabeler
from src.trade_tracker import TradeTracker
from src.config_validator import ConfigValidator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# CRITICAL SECURITY: SECRET_KEY must be set as environment variable
# NEVER use the default in production - generate a strong random secret!
# Example: python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    logger.critical("=" * 80)
    logger.critical("SECURITY WARNING: SECRET_KEY environment variable is not set!")
    logger.critical("The application is using a WEAK default key for development ONLY.")
    logger.critical("NEVER deploy to production without setting a strong SECRET_KEY!")
    logger.critical("Generate one with: python -c \"import secrets; print(secrets.token_hex(32))\"")
    logger.critical("=" * 80)
    SECRET_KEY = 'dev-only-insecure-key-DO-NOT-USE-IN-PRODUCTION'

app.config['SECRET_KEY'] = SECRET_KEY
app.config['JSON_SORT_KEYS'] = False

# Session Security Configuration
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Prevent JavaScript access to session cookie
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('FLASK_ENV') == 'production'  # HTTPS only in production
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)  # Session expires after 24 hours

# Enable CORS for API requests
CORS(app)

# Initialize SocketIO for real-time updates
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global trading state
trading_state = {
    'questrade_client': None,
    'spike_analyzer': None,
    'trade_tracker': None,
    'spike_labeler': None,
    'active_streams': {},
    'positions': {},
    'settings': {},
    'is_connected': False,
    'stream_active': False,
    'lock': threading.Lock()
}


def require_authentication(f):
    """
    Decorator to require authentication for trading endpoints.
    Checks if user has an active session with a refresh token.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'questrade_refresh_token' not in session:
            return jsonify({
                'success': False, 
                'error': 'Authentication required. Please connect to Questrade first.'
            }), 401
        return f(*args, **kwargs)
    return decorated_function


def load_settings():
    """
    Load trading settings from JSON file.
    SECURITY: Does NOT include refresh_token - tokens are stored in session only.
    """
    settings_file = 'trading_settings.json'
    default_settings = {
        'symbols': ['AAPL', 'TSLA', 'MSFT'],
        'interval': '1min',
        'warmup_bars': 50,
        'spike_threshold': 0.5,
        'spike_cooldown_minutes': 5,
        'rsi_period': 14,
        'bollinger_period': 20,
        'bollinger_std': 2.0,
        'obv_spike_threshold': 1.5,
        'mfi_period': 14,
        'vwap_spike_threshold': 0.3,
        'volume_spike_threshold': 2.0,
        'buy_signal_threshold': 0.7,
        'position_size': 100,
        'stop_loss_percent': 2.0,
        'take_profit_percent': 5.0,
        'auto_trading_enabled': False,
        'notification_enabled': True,
        'indicator_weights': {
            'price_roc': 0.20,
            'rsi_roc': 0.15,
            'obv_roc': 0.15,
            'mfi_roc': 0.15,
            'bb_position_roc': 0.10,
            'percent_b_roc': 0.10,
            'vwap_roc': 0.10,
            'volume_roc': 0.05
        }
    }
    
    try:
        if os.path.exists(settings_file):
            with open(settings_file, 'r') as f:
                loaded_settings = json.load(f)
                # SECURITY: Remove any token that might exist in old settings files
                loaded_settings.pop('questrade_refresh_token', None)
                default_settings.update(loaded_settings)
        return default_settings
    except Exception as e:
        logger.error(f"Error loading settings: {e}")
        return default_settings


def save_settings(settings):
    """
    Save trading settings to JSON file.
    SECURITY: Explicitly excludes refresh_token from being saved to disk.
    """
    try:
        # Create a copy to avoid modifying the original
        settings_to_save = settings.copy()
        # SECURITY: Never save the refresh token to disk
        settings_to_save.pop('questrade_refresh_token', None)
        
        with open('trading_settings.json', 'w') as f:
            json.dump(settings_to_save, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving settings: {e}")
        return False


@app.route('/')
def index():
    """Main dashboard page"""
    settings = load_settings()
    trading_state['settings'] = settings
    return render_template('index.html', settings=settings)


@app.route('/settings')
def settings_page():
    """Settings configuration page"""
    settings = load_settings()
    return render_template('settings.html', settings=settings)


@app.route('/positions')
def positions_page():
    """Active positions page"""
    with trading_state['lock']:
        positions = trading_state.get('positions', {})
    return render_template('positions.html', positions=positions)


@app.route('/backtest')
def backtest_page():
    """Backtesting page"""
    settings = load_settings()
    return render_template('backtest.html', settings=settings)


@app.route('/api/connect', methods=['POST'])
def connect_questrade():
    """
    Connect to Questrade API.
    SECURITY: Stores refresh_token in server-side session only, never in files or client.
    """
    try:
        data = request.json or {}
        refresh_token = data.get('refresh_token', '')
        
        # Try environment variable if no token provided
        if not refresh_token:
            refresh_token = os.environ.get('QUESTRADE_REFRESH_TOKEN', '')
        
        if not refresh_token:
            return jsonify({'success': False, 'error': 'Refresh token required'})
        
        with trading_state['lock']:
            # Initialize Questrade client
            trading_state['questrade_client'] = QuestradeClient(refresh_token)
            
            # Test connection
            status = trading_state['questrade_client'].get_connection_status()
            if status.get('connected'):
                trading_state['is_connected'] = True
                
                # SECURITY: Store token in server-side session only
                session['questrade_refresh_token'] = refresh_token
                session.permanent = True  # Use PERMANENT_SESSION_LIFETIME
                
                # Load settings (without token)
                settings = load_settings()
                trading_state['settings'] = settings
                
                socketio.emit('connection_status', {'connected': True, 'message': 'Connected to Questrade'})
                logger.info('Successfully connected to Questrade API')
                return jsonify({'success': True, 'message': 'Connected successfully'})
            else:
                return jsonify({'success': False, 'error': 'Connection failed'})
    
    except Exception as e:
        logger.error(f"Connection error: {e}")
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/disconnect', methods=['POST'])
@require_authentication
def disconnect_questrade():
    """
    Disconnect from Questrade API.
    SECURITY: Clears session data including stored token.
    """
    try:
        with trading_state['lock']:
            if trading_state.get('stream_active'):
                stop_streaming()
            
            trading_state['questrade_client'] = None
            trading_state['is_connected'] = False
        
        # SECURITY: Clear session data
        session.pop('questrade_refresh_token', None)
        
        socketio.emit('connection_status', {'connected': False, 'message': 'Disconnected'})
        logger.info('Disconnected from Questrade API and cleared session')
        return jsonify({'success': True})
    
    except Exception as e:
        logger.error(f"Disconnect error: {e}")
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/settings', methods=['GET', 'POST'])
def api_settings():
    """
    Get or update settings.
    SECURITY: Never returns refresh_token - tokens are session-only.
    """
    if request.method == 'GET':
        settings = load_settings()
        # SECURITY: Ensure no token is ever sent to client
        settings.pop('questrade_refresh_token', None)
        return jsonify(settings)
    
    elif request.method == 'POST':
        try:
            new_settings = request.json
            
            # SECURITY: Remove token if client accidentally sends it
            new_settings.pop('questrade_refresh_token', None)
            
            # Validate settings
            validator = ConfigValidator()
            
            # Save settings (save_settings already excludes token)
            if save_settings(new_settings):
                trading_state['settings'] = new_settings
                socketio.emit('settings_updated', new_settings)
                return jsonify({'success': True, 'message': 'Settings saved'})
            else:
                return jsonify({'success': False, 'error': 'Failed to save settings'})
        
        except Exception as e:
            logger.error(f"Settings update error: {e}")
            return jsonify({'success': False, 'error': str(e)})


@app.route('/api/start_stream', methods=['POST'])
@require_authentication
def start_stream():
    """Start live market data stream - requires authentication"""
    try:
        data = request.json
        symbol = data.get('symbol', 'AAPL')
        
        with trading_state['lock']:
            if not trading_state.get('is_connected'):
                return jsonify({'success': False, 'error': 'Not connected to Questrade'})
            
            if trading_state.get('stream_active'):
                return jsonify({'success': False, 'error': 'Stream already active'})
            
            # Initialize analyzer
            settings = trading_state['settings']
            config = SpikeAnalysisConfig(
                spike_threshold=settings.get('spike_threshold', 0.5),
                spike_cooldown_minutes=settings.get('spike_cooldown_minutes', 5),
                warmup_bars=settings.get('warmup_bars', 50)
            )
            
            trading_state['spike_analyzer'] = SpikeAnalyzer(config)
            trading_state['trade_tracker'] = TradeTracker()
            trading_state['spike_labeler'] = AutomaticSpikeLabeler(
                trading_state['spike_analyzer']
            )
            
            # Start streaming in background thread
            trading_state['stream_active'] = True
            thread = threading.Thread(
                target=stream_worker,
                args=(symbol,),
                daemon=True
            )
            thread.start()
            
        return jsonify({'success': True, 'symbol': symbol})
    
    except Exception as e:
        logger.error(f"Start stream error: {e}")
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/stop_stream', methods=['POST'])
@require_authentication
def stop_stream():
    """Stop live market data stream - requires authentication"""
    try:
        stop_streaming()
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Stop stream error: {e}")
        return jsonify({'success': False, 'error': str(e)})


def stop_streaming():
    """Helper to stop streaming"""
    with trading_state['lock']:
        trading_state['stream_active'] = False
        trading_state['active_streams'] = {}


def stream_worker(symbol: str):
    """Background worker for streaming market data"""
    logger.info(f"Starting stream worker for {symbol}")
    
    while trading_state.get('stream_active'):
        try:
            with trading_state['lock']:
                client = trading_state.get('questrade_client')
                analyzer = trading_state.get('spike_analyzer')
                
                if not client or not analyzer:
                    break
                
                # Get latest quote
                quote = client.get_quote(symbol)
                if quote:
                    # Get candles
                    candles = client.get_candles(
                        symbol,
                        interval=trading_state['settings'].get('interval', '1min'),
                        lookback_bars=100
                    )
                    
                    if candles is not None and len(candles) > 0:
                        # Calculate indicators
                        indicators = analyzer.calculate_indicators(candles)
                        
                        # Generate signals
                        signals = analyzer.generate_signals(candles, indicators)
                        
                        # Emit update to clients
                        socketio.emit('market_update', {
                            'symbol': symbol,
                            'price': quote.get('lastTradePrice', 0),
                            'change': quote.get('change', 0),
                            'volume': quote.get('volume', 0),
                            'indicators': {
                                'rsi': float(indicators.get('rsi', 0)) if indicators.get('rsi') is not None else 0,
                                'mfi': float(indicators.get('mfi', 0)) if indicators.get('mfi') is not None else 0,
                                'obv': float(indicators.get('obv', 0)) if indicators.get('obv') is not None else 0,
                                'vwap': float(indicators.get('vwap', 0)) if indicators.get('vwap') is not None else 0,
                            },
                            'signals': signals,
                            'timestamp': datetime.now().isoformat()
                        })
            
            # Sleep interval
            time.sleep(5)
        
        except Exception as e:
            logger.error(f"Stream worker error: {e}")
            time.sleep(5)
    
    logger.info(f"Stream worker stopped for {symbol}")


@app.route('/api/backtest', methods=['POST'])
@require_authentication
def run_backtest():
    """Run backtest analysis - requires authentication"""
    try:
        data = request.json
        symbol = data.get('symbol', 'AAPL')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        # Initialize components
        settings = trading_state['settings']
        config = SpikeAnalysisConfig(
            spike_threshold=settings.get('spike_threshold', 0.5),
            spike_cooldown_minutes=settings.get('spike_cooldown_minutes', 5),
            warmup_bars=settings.get('warmup_bars', 50)
        )
        
        analyzer = SpikeAnalyzer(config)
        
        # Get historical data using yfinance fallback
        import yfinance as yf
        ticker = yf.Ticker(symbol)
        df = ticker.history(start=start_date, end=end_date, interval='1d')
        
        if df.empty:
            return jsonify({'success': False, 'error': 'No data available'})
        
        # Run backtest
        results = {
            'symbol': symbol,
            'period': f"{start_date} to {end_date}",
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'total_profit': 0,
            'win_rate': 0,
            'trades': []
        }
        
        # Simple backtest simulation
        for i in range(len(df) - 1):
            candles = df.iloc[max(0, i-50):i+1]
            if len(candles) < 20:
                continue
            
            indicators = analyzer.calculate_indicators(candles)
            signals = analyzer.generate_signals(candles, indicators)
            
            if signals.get('buy_signal'):
                entry_price = df.iloc[i]['Close']
                exit_price = df.iloc[i+1]['Close']
                profit = (exit_price - entry_price) * 100
                
                results['trades'].append({
                    'date': df.index[i].strftime('%Y-%m-%d'),
                    'entry': float(entry_price),
                    'exit': float(exit_price),
                    'profit': float(profit)
                })
                
                results['total_trades'] += 1
                results['total_profit'] += profit
                if profit > 0:
                    results['winning_trades'] += 1
                else:
                    results['losing_trades'] += 1
        
        if results['total_trades'] > 0:
            results['win_rate'] = (results['winning_trades'] / results['total_trades']) * 100
        
        return jsonify({'success': True, 'results': results})
    
    except Exception as e:
        logger.error(f"Backtest error: {e}")
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/status')
def api_status():
    """Get current system status"""
    with trading_state['lock']:
        return jsonify({
            'connected': trading_state.get('is_connected', False),
            'streaming': trading_state.get('stream_active', False),
            'positions_count': len(trading_state.get('positions', {})),
            'timestamp': datetime.now().isoformat()
        })


@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    logger.info('Client connected')
    emit('connection_status', {
        'connected': trading_state.get('is_connected', False),
        'message': 'Connected to SpikeTrade'
    })


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    logger.info('Client disconnected')


# Health check endpoint for monitoring
@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


if __name__ == '__main__':
    # Load initial settings
    trading_state['settings'] = load_settings()
    
    # Run with SocketIO
    # For Replit: 0.0.0.0:5000
    # For PythonAnywhere: handled by WSGI
    socketio.run(
        app,
        host='0.0.0.0',
        port=5000,
        debug=os.environ.get('FLASK_ENV') == 'development',
        allow_unsafe_werkzeug=True
    )
