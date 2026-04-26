import json
import os
import logging

# Logging setup
logger = logging.getLogger(__name__)

# ---  Start of Correction ---
# 1. Define absolute path for settings file
# This ensures we always find the file, regardless of where the script is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE_PATH = os.path.join(BASE_DIR, 'config.json')
# --- End of Correction ---


# Load settings from a single JSON file
def load_config():
    try:
        # 2. Use absolute path instead of relative path
        with open(CONFIG_FILE_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
            logger.info(f"Settings loaded successfully from {CONFIG_FILE_PATH}")
            return data.get('languages', {}), data.get('print_settings', {})
    except FileNotFoundError:
        logger.error(f"File {CONFIG_FILE_PATH} not found")
        return {}, {}
    except json.JSONDecodeError as e:
        logger.error(f"Error reading file {CONFIG_FILE_PATH}: {e}")
        return {}, {}
    except Exception as e:
        logger.error(f"Unexpected error while loading file {CONFIG_FILE_PATH}: {e}", exc_info=True)
        return {}, {}

# Load settings on startup
languages, print_settings = load_config()

# Function to reload settings dynamically
def reload_config():
    global languages, print_settings
    languages, print_settings = load_config()
    logger.info("Settings reloaded successfully")