import win32print
import logging

# Logging setup
logger = logging.getLogger(__name__)

def list_printers():
    """
    Lists all installed printers in Windows.
    Returns a list of printer names.
    """
    logger.info("Starting to fetch printer list")
    try:
        printers = win32print.EnumPrinters(2)
        if not printers:
            logger.warning("No printers found")
            return []
        
        printer_list = [printer[2] for printer in printers]
        logger.info(f"Found {len(printer_list)} printers: {printer_list}")
        return printer_list
    except Exception as e:
        logger.error(f"Error fetching printer list: {e}", exc_info=True)
        return []