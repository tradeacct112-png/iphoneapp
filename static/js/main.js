/**
 * SpikeTrade Mobile Web App - Main JavaScript
 * WebSocket and API Integration
 */

// Initialize Socket.IO connection
let socket = null;
let isConnected = false;
let isStreaming = false;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeSocketIO();
    setupEventListeners();
    checkConnectionStatus();
});

/**
 * Initialize Socket.IO connection
 */
function initializeSocketIO() {
    socket = io({
        reconnection: true,
        reconnectionDelay: 1000,
        reconnectionDelayMax: 5000,
        reconnectionAttempts: 5
    });
    
    // Connection events
    socket.on('connect', function() {
        console.log('Connected to server');
        updateConnectionBadge(true);
    });
    
    socket.on('disconnect', function() {
        console.log('Disconnected from server');
        updateConnectionBadge(false);
    });
    
    // Data events
    socket.on('connection_status', function(data) {
        console.log('Connection status:', data);
        isConnected = data.connected;
        updateUIConnectionState(data.connected);
        
        if (data.message) {
            showToast(data.message, data.connected ? 'success' : 'info');
        }
    });
    
    socket.on('market_update', function(data) {
        console.log('Market update:', data);
        updateMarketData(data);
    });
    
    socket.on('settings_updated', function(data) {
        console.log('Settings updated:', data);
        showToast('Settings updated successfully', 'success');
    });
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // Handle form submissions
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
        });
    });
}

/**
 * Update connection badge in navbar
 */
function updateConnectionBadge(connected) {
    const badge = document.getElementById('connectionStatus');
    if (badge) {
        if (connected) {
            badge.innerHTML = '<i class="bi bi-circle-fill text-success"></i> Online';
            badge.className = 'badge bg-success';
        } else {
            badge.innerHTML = '<i class="bi bi-circle-fill"></i> Offline';
            badge.className = 'badge bg-secondary';
        }
    }
}

/**
 * Update UI based on connection state
 */
function updateUIConnectionState(connected) {
    const connectionForm = document.getElementById('connectionForm');
    const disconnectSection = document.getElementById('disconnectSection');
    const startStreamBtn = document.getElementById('startStreamBtn');
    
    if (connectionForm && disconnectSection) {
        if (connected) {
            connectionForm.classList.add('d-none');
            disconnectSection.classList.remove('d-none');
        } else {
            connectionForm.classList.remove('d-none');
            disconnectSection.classList.add('d-none');
        }
    }
    
    if (startStreamBtn) {
        startStreamBtn.disabled = !connected;
    }
}

/**
 * Connect to Questrade
 */
function connectQuestrade() {
    const refreshToken = document.getElementById('refreshToken').value.trim();
    
    if (!refreshToken) {
        showToast('Please enter a refresh token', 'warning');
        return;
    }
    
    showToast('Connecting to Questrade...', 'info');
    
    fetch('/api/connect', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            refresh_token: refreshToken
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('Connected successfully!', 'success');
            isConnected = true;
            updateUIConnectionState(true);
        } else {
            showToast('Connection failed: ' + data.error, 'danger');
        }
    })
    .catch(error => {
        console.error('Connection error:', error);
        showToast('Connection error. Please try again.', 'danger');
    });
}

/**
 * Disconnect from Questrade
 */
function disconnectQuestrade() {
    fetch('/api/disconnect', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('Disconnected', 'info');
            isConnected = false;
            updateUIConnectionState(false);
        }
    })
    .catch(error => {
        console.error('Disconnect error:', error);
        showToast('Disconnect error', 'danger');
    });
}

/**
 * Start market data stream
 */
function startStream() {
    const symbolSelect = document.getElementById('symbolSelect');
    const symbol = symbolSelect ? symbolSelect.value : 'AAPL';
    
    showToast('Starting stream for ' + symbol + '...', 'info');
    
    fetch('/api/start_stream', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            symbol: symbol
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('Stream started for ' + data.symbol, 'success');
            isStreaming = true;
            updateStreamButtons(true);
        } else {
            showToast('Failed to start stream: ' + data.error, 'danger');
        }
    })
    .catch(error => {
        console.error('Stream error:', error);
        showToast('Stream error', 'danger');
    });
}

/**
 * Stop market data stream
 */
function stopStream() {
    fetch('/api/stop_stream', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('Stream stopped', 'info');
            isStreaming = false;
            updateStreamButtons(false);
        }
    })
    .catch(error => {
        console.error('Stop stream error:', error);
        showToast('Error stopping stream', 'danger');
    });
}

/**
 * Update stream control buttons
 */
function updateStreamButtons(streaming) {
    const startBtn = document.getElementById('startStreamBtn');
    const stopBtn = document.getElementById('stopStreamBtn');
    
    if (startBtn && stopBtn) {
        if (streaming) {
            startBtn.classList.add('d-none');
            stopBtn.classList.remove('d-none');
        } else {
            startBtn.classList.remove('d-none');
            stopBtn.classList.add('d-none');
        }
    }
}

/**
 * Update market data display
 */
function updateMarketData(data) {
    // Update price display
    const priceEl = document.getElementById('currentPrice');
    if (priceEl) {
        priceEl.textContent = '$' + data.price.toFixed(2);
    }
    
    // Update change
    const changeEl = document.getElementById('priceChange');
    if (changeEl) {
        const change = data.change || 0;
        changeEl.textContent = (change >= 0 ? '+' : '') + change.toFixed(2) + '%';
        changeEl.className = change >= 0 ? 'text-success' : 'text-danger';
    }
    
    // Update volume
    const volumeEl = document.getElementById('volume');
    if (volumeEl) {
        volumeEl.textContent = formatNumber(data.volume);
    }
    
    // Update buy signal
    const signalEl = document.getElementById('buySignal');
    if (signalEl && data.signals) {
        const probability = data.signals.buy_probability || 0;
        signalEl.textContent = (probability * 100).toFixed(1) + '%';
        signalEl.className = probability > 0.7 ? 'text-success fw-bold' : '';
    }
    
    // Update indicators
    updateIndicators(data.indicators);
    
    // Update chart if it exists
    if (typeof updateChart === 'function') {
        updateChart(data.price, data.timestamp);
    }
    
    // Add signal alert if significant
    if (data.signals && data.signals.buy_signal) {
        addSignalAlert(data.symbol, data.signals.buy_probability);
    }
}

/**
 * Update technical indicators
 */
function updateIndicators(indicators) {
    if (!indicators) return;
    
    // RSI
    updateIndicator('rsi', indicators.rsi, 0, 100);
    
    // MFI
    updateIndicator('mfi', indicators.mfi, 0, 100);
    
    // OBV
    const obvEl = document.getElementById('obvValue');
    if (obvEl && indicators.obv) {
        obvEl.textContent = formatNumber(indicators.obv);
    }
    
    // VWAP
    const vwapEl = document.getElementById('vwapValue');
    if (vwapEl && indicators.vwap) {
        vwapEl.textContent = '$' + indicators.vwap.toFixed(2);
    }
}

/**
 * Update individual indicator
 */
function updateIndicator(name, value, min, max) {
    const valueEl = document.getElementById(name + 'Value');
    const progressEl = document.getElementById(name + 'Progress');
    
    if (valueEl && value !== undefined && value !== null) {
        valueEl.textContent = value.toFixed(1);
        
        // Color coding for RSI/MFI
        if (value > 70) {
            valueEl.className = 'badge bg-danger';
        } else if (value < 30) {
            valueEl.className = 'badge bg-success';
        } else {
            valueEl.className = 'badge bg-secondary';
        }
    }
    
    if (progressEl && value !== undefined && value !== null) {
        const percent = ((value - min) / (max - min)) * 100;
        progressEl.style.width = percent + '%';
        
        if (value > 70) {
            progressEl.className = 'progress-bar bg-danger';
        } else if (value < 30) {
            progressEl.className = 'progress-bar bg-success';
        } else {
            progressEl.className = 'progress-bar';
        }
    }
}

/**
 * Add signal alert to list
 */
function addSignalAlert(symbol, probability) {
    const signalList = document.getElementById('signalList');
    if (!signalList) return;
    
    // Clear placeholder
    if (signalList.querySelector('.text-muted')) {
        signalList.innerHTML = '';
    }
    
    const alert = document.createElement('div');
    alert.className = 'signal-alert buy mb-2';
    alert.innerHTML = `
        <div class="d-flex justify-content-between align-items-center">
            <div>
                <strong>${symbol}</strong>
                <small class="text-muted ms-2">${new Date().toLocaleTimeString()}</small>
            </div>
            <span class="badge bg-success">${(probability * 100).toFixed(1)}%</span>
        </div>
    `;
    
    signalList.insertBefore(alert, signalList.firstChild);
    
    // Keep only last 10 alerts
    while (signalList.children.length > 10) {
        signalList.removeChild(signalList.lastChild);
    }
    
    // Show toast notification
    showToast(`BUY signal for ${symbol} (${(probability * 100).toFixed(1)}%)`, 'success');
}

/**
 * Check connection status
 */
function checkConnectionStatus() {
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            isConnected = data.connected;
            isStreaming = data.streaming;
            updateUIConnectionState(data.connected);
            updateStreamButtons(data.streaming);
        })
        .catch(error => {
            console.error('Status check error:', error);
        });
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toastEl = document.getElementById('notificationToast');
    const toastBody = document.getElementById('toastBody');
    
    if (toastEl && toastBody) {
        toastBody.textContent = message;
        toastEl.className = 'toast bg-' + (type === 'danger' ? 'danger' : type === 'success' ? 'success' : 'info') + ' text-white';
        
        const toast = new bootstrap.Toast(toastEl);
        toast.show();
    }
}

/**
 * Format large numbers
 */
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

/**
 * Refresh status periodically
 */
setInterval(function() {
    if (document.visibilityState === 'visible') {
        checkConnectionStatus();
    }
}, 30000); // Every 30 seconds
