import os

class Config:
    # Ollama Configuration - Will be set dynamically
    OLLAMA_BASE_URL = "http://localhost:11434"
    MAIN_MODEL = "phi:latest"  # Default, but will be updated dynamically
    
    # Voice Configuration
    VOICE_TIMEOUT = 8
    PHRASE_TIME_LIMIT = 15
    
    # Search Configuration
    SEARCH_MAX_RESULTS = 5
    
    # Language Configuration
    SUPPORTED_LANGUAGES = {
        'en': 'English',
        'hi': 'Hindi'
    }
    
    # Default Cities for quick access
    DEFAULT_CITIES = [
        "Delhi", "Mumbai", "Jaipur", "Agra", "Goa", 
        "Kerala", "Varanasi", "Udaipur", "Kolkata", "Chennai"
    ]