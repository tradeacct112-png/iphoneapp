# SpikeTrade Flask Mobile Web App - Deployment Guide

## 🚀 Deployment Options

### Option 1: Replit Deployment (Recommended for Development)

SpikeTrade is **already configured** for Replit! Just follow these steps:

#### Quick Start on Replit:
1. **The app is ready to run** - Dependencies are already installed
2. **Start the workflow** - Click the "Run" button or restart the workflow
3. **Access your app** - Open the webview to see your trading dashboard
4. **Configure API** - Enter your Questrade refresh token in the settings

#### Replit Configuration Details:
- **Host**: `0.0.0.0` (configured for Replit proxy)
- **Port**: `5000` (required for Replit webview)
- **Workflow**: Configured to run `python app.py`
- **Environment**: All dependencies managed via `pyproject.toml` and `uv`

#### Important Notes for Replit:
- The app binds to `0.0.0.0:5000` which is required for Replit's webview
- WebSocket support is enabled for real-time updates
- All settings are persisted in `trading_settings.json`

---

### Option 2: PythonAnywhere Deployment (Production)

#### Prerequisites:
- PythonAnywhere account (free or paid)
- Questrade API refresh token
- Basic familiarity with Bash console

#### Step 1: Upload Your Code

**Option A - Via Git (Recommended):**
```bash
# In PythonAnywhere Bash console
cd ~
git clone https://github.com/yourusername/spiketrade.git
cd spiketrade
```

**Option B - Via Files Tab:**
1. Go to Files tab in PythonAnywhere dashboard
2. Upload all project files to `/home/yourusername/spiketrade/`

#### Step 2: Create Virtual Environment

```bash
# In PythonAnywhere Bash console
cd ~/spiketrade
mkvirtualenv --python=/usr/bin/python3.10 spiketrade-env
workon spiketrade-env
pip install -r requirements.txt
```

**Important**: This may take 5-10 minutes as there are many dependencies.

#### Step 3: Configure Web App

1. Go to **Web** tab in PythonAnywhere
2. Click **"Add a new web app"**
3. Choose **"Manual configuration"** (NOT Flask quickstart)
4. Select **Python 3.10**

#### Step 4: Configure WSGI File

1. In the Web tab, click on **WSGI configuration file** link
2. Replace ALL content with:

```python
import sys
import os

# IMPORTANT: Replace 'yourusername' with your actual PythonAnywhere username
project_home = '/home/yourusername/spiketrade'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Set environment variables
os.environ['SECRET_KEY'] = 'your-secret-key-change-this'
os.environ['FLASK_ENV'] = 'production'

# Import the Flask app
from app import app as application

# Optional: Disable debug mode in production
application.config['DEBUG'] = False
```

#### Step 5: Set Virtual Environment Path

1. In the Web tab, find the **"Virtualenv"** section
2. Enter: `/home/yourusername/.virtualenvs/spiketrade-env`
3. Click the checkmark to save

#### Step 6: Static Files Configuration (Optional but Recommended)

In the Web tab, under **"Static files"**, add:

| URL | Directory |
|-----|-----------|
| /static/ | /home/yourusername/spiketrade/static/ |

#### Step 7: Reload Web App

1. Scroll to top of Web tab
2. Click the big green **"Reload"** button
3. Wait 10-15 seconds

#### Step 8: Test Your App

Visit: `https://yourusername.pythonanywhere.com`

You should see the SpikeTrade dashboard!

---

## 🔧 Post-Deployment Configuration

### 1. Configure Questrade API

1. Open your deployed app
2. Navigate to **Dashboard**
3. Enter your Questrade refresh token
4. Click **Connect**

### 2. Adjust Trading Settings

1. Go to **Settings** page
2. Configure:
   - Trading symbols (AAPL, TSLA, etc.)
   - Data interval (1min, 5min, etc.)
   - Spike detection thresholds
   - Technical indicators
   - Risk parameters

### 3. Test Live Streaming

1. Connect to Questrade first
2. Select a symbol from dropdown
3. Click **Start** to begin live streaming
4. Monitor real-time price updates and indicators

---

## 📱 Mobile Access

The app is fully mobile-responsive!

### Features:
- **Touch-friendly controls** - All buttons are 44px+ for easy tapping
- **Responsive charts** - Charts adapt to screen size
- **Mobile navigation** - Hamburger menu on small screens
- **Portrait & landscape** - Works in both orientations
- **Progressive Web App** - Can be added to home screen

### Add to Home Screen:

**iPhone/iPad:**
1. Open app in Safari
2. Tap Share button
3. Tap "Add to Home Screen"
4. Tap "Add"

**Android:**
1. Open app in Chrome
2. Tap menu (⋮)
3. Tap "Add to Home screen"
4. Tap "Add"

---

## 🔐 Security Best Practices

### For PythonAnywhere:

1. **Change Secret Key:**
   Edit `wsgi.py` and set a strong random secret key:
   ```python
   os.environ['SECRET_KEY'] = 'your-very-long-random-secret-key-here'
   ```

2. **Protect API Tokens:**
   - Never commit refresh tokens to Git
   - Store tokens in environment variables or WSGI config

3. **Enable HTTPS:**
   - PythonAnywhere provides free HTTPS
   - Always use HTTPS for production

4. **Limit Access (Optional):**
   Add password protection in `app.py`:
   ```python
   from flask_httpauth import HTTPBasicAuth
   auth = HTTPBasicAuth()
   
   @app.before_request
   @auth.login_required
   def require_auth():
       pass
   ```

---

## 🐛 Troubleshooting

### Issue: 502 Bad Gateway on PythonAnywhere

**Solution:**
1. Check WSGI file has correct username path
2. Verify virtual environment path is correct
3. Check error log in Web tab
4. Ensure `app.run()` is wrapped in `if __name__ == '__main__':`

### Issue: WebSocket not working

**Solution:**
- PythonAnywhere free accounts don't support WebSockets
- Upgrade to paid account or use polling alternative
- For Replit, WebSockets work out of the box

### Issue: ModuleNotFoundError

**Solution:**
```bash
workon spiketrade-env
pip install -r requirements.txt
```

### Issue: Can't connect to Questrade

**Solution:**
1. Verify refresh token is valid
2. Check token hasn't expired
3. Ensure Questrade API is accessible from your server
4. Check browser console for error messages

---

## 📊 Features Overview

### Dashboard:
- ✅ Real-time price streaming
- ✅ Technical indicators (RSI, MFI, OBV, VWAP)
- ✅ Buy signal probability
- ✅ Live chart updates
- ✅ Signal alerts

### Settings:
- ✅ Customizable trading symbols
- ✅ Adjustable technical indicator parameters
- ✅ Risk management settings (stop loss, take profit)
- ✅ Indicator weight configuration
- ✅ Auto-trading toggle

### Positions:
- ✅ Active position tracking
- ✅ Profit/loss calculation
- ✅ Position management

### Backtest:
- ✅ Historical strategy testing
- ✅ Performance metrics
- ✅ Equity curve visualization
- ✅ Trade history

---

## 💡 Tips for Best Performance

1. **Use 5-minute or higher intervals** for lower data usage
2. **Limit symbols to 3-5** for optimal performance
3. **Enable notifications** for important signals
4. **Regular backtest** to optimize settings
5. **Monitor API limits** to avoid rate limiting

---

## 🆘 Support

### Common Issues:
- Check the error logs in your deployment platform
- Verify all environment variables are set
- Ensure dependencies are installed
- Test with a simple symbol first (like AAPL)

### Resources:
- **Flask Documentation**: https://flask.palletsprojects.com/
- **PythonAnywhere Help**: https://help.pythonanywhere.com/
- **Questrade API**: https://www.questrade.com/api

---

## 📝 Environment Variables

Set these in your deployment:

```bash
# Required
SECRET_KEY=your-secret-key-here

# Optional
FLASK_ENV=production
QUESTRADE_REFRESH_TOKEN=your-token-here
```

---

## 🔄 Updating Your App

### On PythonAnywhere:
```bash
cd ~/spiketrade
git pull origin main  # if using git
workon spiketrade-env
pip install -r requirements.txt --upgrade
```

Then reload your web app from the Web tab.

### On Replit:
Changes are automatically detected and the workflow restarts.

---

## ✅ Deployment Checklist

**Before Going Live:**
- [ ] All dependencies installed
- [ ] Secret key changed from default
- [ ] Questrade token configured
- [ ] Settings customized
- [ ] Tested on mobile device
- [ ] Error logging enabled
- [ ] HTTPS enabled
- [ ] Backup trading settings file

**Post-Deployment:**
- [ ] Test connection to Questrade
- [ ] Verify real-time streaming works
- [ ] Run a backtest
- [ ] Check mobile responsiveness
- [ ] Test all features end-to-end

---

## 🎉 Success!

Your SpikeTrade mobile web app is now deployed and ready for trading signal analysis!

**Next Steps:**
1. Configure your Questrade connection
2. Customize your trading settings
3. Run a backtest to validate strategy
4. Start monitoring live signals
5. Refine settings based on results

Happy Trading! 📈
