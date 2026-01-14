"""
Configuration file for Movie Publisher
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# TMDB Settings
TMDB_API_KEY = os.getenv('TMDB_API_KEY', '84fb2a181b30c2e0317833f50e355d3b')
TMDB_LANGUAGE = 'ar'
TMDB_NETFLIX_PROVIDER = 8

# Telegram Settings
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '8386324730:AAEeztB-QX1uZzBNQ5HLwLZgHG7waHG8yss')
TELEGRAM_CHANNEL = os.getenv('TELEGRAM_CHANNEL', '@artflix10')

# Flask Settings
FLASK_HOST = '0.0.0.0'  # Listen on all interfaces
FLASK_PORT = 5000
FLASK_DEBUG = True

# Application Settings
MOVIES_PER_PAGE = 20
CACHE_TIMEOUT = 3600  # 1 hour in seconds
