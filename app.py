import logging
from logging.handlers import TimedRotatingFileHandler
import sys
import os
import json
import pywintypes

# --- ✨✨✨ START: Log setup moved entirely to the top ✨✨✨ ---
# This ensures we catch errors that occur during Imports

# 1. Define log file path
LOG_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILENAME = os.path.join(LOG_DIR, 'printer_service.log')

# 2. Setup main Logger
log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# 3. Setup file writing (for permanent storage)
file_handler = TimedRotatingFileHandler(
    filename=LOG_FILENAME, when='D', interval=1, backupCount=30, encoding='utf-8'
)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(log_formatter)
logger.addHandler(file_handler)

# 4. Setup console output (to see errors directly)
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(log_formatter)
logger.addHandler(console_handler)

# --- ✨✨✨ END: Log block ---


# --- Now we import the rest of the files (which might cause errors) ---
logger.info("--- Starting import of project libraries ---")
try:
    from flask import Flask, request, jsonify
    from flask_cors import CORS
    from utils import calculate_and_print
    from print_functions import print_receipt, print_debt_invoices, print_kitchen_order, print_payment_slip, print_settlement_receipt
    from printers import list_printers
    # This is the import that potentially causes issues
    from config import print_settings, reload_config, languages 
    logger.info("--- Library imports completed successfully ---")
except ImportError as e:
    logger.error(f"!!! Fatal error during library import: {e}", exc_info=True)
    sys.exit(1) # Stop the program if unable to import its files


# --- Initialize Flask Server ---
app = Flask(__name__)
CORS(app)

logger.info("Loading Flask application...")
logger.info(f"Path of app.py: {os.path.abspath(__file__)}")

@app.route('/print', methods=['POST'])
def handle_print_request():
    if not request.is_json:
        logger.warning("Print request is not in JSON format")
        return jsonify({"error": "Request must be in JSON format"}), 400
    
    data = request.get_json()
    logger.info("="*30)
    logger.info("Received new print request with the following data:")
    logger.info(json.dumps(data, indent=2, ensure_ascii=False))
    
    printer_name = data.get('printer_name')
    if not printer_name:
        logger.warning("Printer name not specified in request.")
        return jsonify({"error": "Printer name (printer_name) must be specified in the request."}), 400
    
    theme = data.get('theme', 'default')
    # Ensure 'print_settings' is not empty
    if not print_settings:
        logger.error("!!! 'print_settings' variable is empty. Is config.json valid?")
    
    if theme not in print_settings:
        logger.warning(f"Theme {theme} not found, using default theme")
        theme = 'default'

    language = data.get('language', 'ar')
    if language not in languages:
        logger.warning(f"Language {language} not found, using default language 'ar'")
        language = 'ar'

    try:
        print_type = data.get('type', 'receipt')
        
        if print_type == 'receipt':
            calculate_and_print(data, print_receipt, "Sales Invoice", printer_name, theme=theme, language=language)
        
        elif print_type in ['debt_summary', 'debt_invoices']:
            data['type'] = print_type
            calculate_and_print(data, print_debt_invoices, "Debt Invoice", printer_name, theme=theme, language=language)
        
        elif print_type == 'kitchen_order':
            if 'items' in data and 'articlesVendus' not in data:
                data['articlesVendus'] = data['items']
            calculate_and_print(data, print_kitchen_order, "Kitchen Order", printer_name, theme=theme, language=language)
        
        elif print_type == 'payment_slip':
            calculate_and_print(data, print_payment_slip, "Payment Slip", printer_name, theme=theme, language=language)
        
        elif print_type == 'settlement_receipt':
            calculate_and_print(data, print_settlement_receipt, "Settlement Receipt", printer_name, theme=theme, language=language)
            
        else:
            logger.warning(f"Unknown print type: {print_type}")
            return jsonify({"error": "Print type not supported."}), 400

        logger.info("Data sent to printer successfully.")
        return jsonify({"status": "Sent to printer successfully"}), 200
        
    except (ConnectionError, pywintypes.error) as e:
        logger.error(f"Error connecting to printer or its settings: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        logger.error(f"Fatal error during print operation: {e}", exc_info=True)
        return jsonify({"error": f"Unexpected error occurred: {e}"}), 500

@app.route('/printers', methods=['GET'])
def get_printers():
    logger.info("Received request to fetch printer list")
    try:
        printers = list_printers()
        if not printers:
            logger.warning("No printers found.")
            return jsonify({"printers": [], "message": "No printers found."}), 200
        logger.info(f"Fetched {len(printers)} printers: {printers}")
        return jsonify({"printers": printers}), 200
    except Exception as e:
        logger.error(f"Error fetching printer list: {e}", exc_info=True)
        return jsonify({"error": f"Failed to fetch printer list: {str(e)}"}), 500

@app.route('/themes', methods=['GET'])
def get_themes():
    logger.info("Received request to fetch themes list")
    try:
        reload_config() # This will log an error if it fails
        themes_list = list(print_settings.keys())
        if not themes_list:
            logger.warning("No themes found (list is empty).")
            return jsonify({"themes": [], "message": "No themes found."}), 200
        logger.info(f"Fetched {len(themes_list)} themes: {themes_list}")
        return jsonify({"themes": themes_list}), 200
    except Exception as e:
        logger.error(f"Error fetching themes list: {e}", exc_info=True)
        return jsonify({"error": f"Failed to fetch themes list: {str(e)}"}), 500

@app.route('/languages', methods=['GET'])
def get_languages():
    logger.info("Received request to fetch languages list")
    try:
        reload_config() # This will log an error if it fails
        languages_list = list(languages.keys())
        if not languages_list:
            logger.warning("No languages found (list is empty).")
            return jsonify({"languages": [], "message": "No languages found."}), 200
        logger.info(f"Fetched {len(languages_list)} languages: {languages_list}")
        return jsonify({"languages": languages_list}), 200
    except Exception as e:
        logger.error(f"Error fetching languages list: {e}", exc_info=True)
        return jsonify({"error": f"Failed to fetch languages list: {str(e)}"}), 500

if __name__ == '__main__':
    port = 53210
    logger.info(f"Print server started at http://127.0.0.1:{port}")
    app.run(host='0.0.0.0', port=port, debug=False, threaded=False)