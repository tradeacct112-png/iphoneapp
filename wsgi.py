"""
WSGI Configuration for PythonAnywhere Deployment
This file is used by PythonAnywhere to serve the Flask application
"""

import sys
import os

# Add your project directory to the sys.path
# Replace 'yourusername' with your actual PythonAnywhere username
project_home = '/home/yourusername/spiketrade'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Import the Flask app from app.py
from app import app as application

# If you need to set environment variables, do it here
# os.environ['SECRET_KEY'] = 'your-secret-key-here'
# os.environ['FLASK_ENV'] = 'production'

# For PythonAnywhere, the application object must be named 'application'
if __name__ == "__main__":
    application.run()
