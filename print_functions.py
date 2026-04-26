from config import print_settings, languages
from utils import format_number, get_column_anchors
import win32con
import win32ui
import logging

# Logging setup
logger = logging.getLogger(__name__)

from config import print_settings, languages
from utils import format_number, get_column_anchors
import win32con
import win32ui
import logging

# Logging setup
logger = logging.getLogger(__name__)

def print_jewelry_transaction(data, calculate_only=False, hDC=None, theme='default', language='ar'):
    """
    Prints a specific transaction receipt for a jewelry store (e.g., selling, buying, repairing)
    with minimal whitespace and compact spacing.
    """
    if theme not in print_settings:
        logger.warning(f"Theme {theme} not found, using default theme")
        theme = 'default'
    if language not in languages:
        logger.warning(f"Language {language} not found, using default language 'ar'")
        language = 'ar'

    lang_dict = languages[language]
    direction = lang_dict.get('direction', 'ltr')
    theme_config = print_settings[theme]
    
    page_width_pixels = theme_config['page_width_pixels']
    center_x = theme_config['center_x']
    
    # Override config margins to be as compact as possible
    margin = 5  # Reduced from config margin (usually 20)
    line_spacing = 5  # Tighter line spacing
    bottom_margin = 10  # Minimal bottom margin
    
    font_config = theme_config['fonts']
    font_title = font_config['title']
    font_large_bold = font_config['normal_bold']
    font_normal = font_config['normal']
    font_small = font_config['small']
    
    label_align = win32con.TA_RIGHT if direction == 'rtl' else win32con.TA_LEFT
    value_align = win32con.TA_LEFT if direction == 'rtl' else win32con.TA_RIGHT
    label_x = page_width_pixels - margin if direction == 'rtl' else margin
    value_x = margin if direction == 'rtl' else page_width_pixels - margin

    # --- Height Calculation Pass ---
    y_pos = margin
    def draw(height):
        nonlocal y_pos
        y_pos += height + line_spacing

    draw(font_title['height']) # Shop Name
    draw(10) # Separator (Reduced space)
    
    if data.get('transactionTimestamp') or data.get('date'):
        draw(font_normal['height'])
        
    draw(font_large_bold['height']) # Customer Name
    draw(font_large_bold['height']) # Operation Type
    draw(10) # Separator (Reduced space)
    
    draw(font_large_bold['height']) # Item Name
    draw(font_large_bold['height']) # Weight
    
    if data.get('note'):
        draw(font_normal['height']) # Note
        
    draw(15) # Separator (Reduced space)
    draw(font_small['height']) # Thanks

    y_pos += bottom_margin # Only a small 10px bottom margin, no extra feed

    if calculate_only:
        return y_pos

    # --- Actual Printing Pass ---
    fonts = {key: win32ui.CreateFont(val) for key, val in font_config.items()}
    y_pos = margin

    def draw_centered_text(text, font, y_offset=None):
        nonlocal y_pos
        hDC.SelectObject(font)
        hDC.SetTextAlign(win32con.TA_CENTER)
        hDC.TextOut(int(center_x), y_pos, text)
        y_pos += (y_offset or font_title['height']) + line_spacing

    def draw_line_separator(y_offset=10):
        nonlocal y_pos
        hDC.MoveTo((margin, y_pos))
        hDC.LineTo((page_width_pixels - margin, y_pos))
        y_pos += y_offset + line_spacing

    def draw_two_column_text(label_key, value, font, font_config_data, y_offset=None):
        nonlocal y_pos
        hDC.SelectObject(font)
        hDC.SetTextAlign(label_align)
        hDC.TextOut(label_x, y_pos, f"{lang_dict.get(label_key, label_key)}")
        hDC.SetTextAlign(value_align)
        hDC.TextOut(value_x, y_pos, str(value))
        y_pos += (y_offset or font_config_data['height']) + line_spacing

    # 1. Header
    shop_name = data.get('shopName', lang_dict.get('shop_name', 'Shop Name'))
    draw_centered_text(shop_name, fonts["title"])
    draw_line_separator(y_offset=10) # Reduced space

    # 2. Time & Customer & Operation
    timestamp = data.get('transactionTimestamp', data.get('date'))
    if timestamp:
        draw_two_column_text('date', timestamp, fonts["normal"], font_normal)
        
    draw_two_column_text('customer_name', data.get('customerFullName', 'N/A'), fonts["normal_bold"], font_large_bold)
    draw_two_column_text('operation_type', data.get('operationType', 'N/A'), fonts["normal_bold"], font_large_bold)
    draw_line_separator(y_offset=10) # Reduced space

    # 3. Item Details
    draw_two_column_text('item_name', data.get('itemName', 'N/A'), fonts["normal_bold"], font_large_bold)
    
    weight_str = f"{data.get('weight', 0)} {lang_dict.get('gram', 'g')}"
    draw_two_column_text('weight', weight_str, fonts["normal_bold"], font_large_bold)
    
    if data.get('note'):
        draw_two_column_text('notes', data.get('note'), fonts["normal"], font_normal)

    draw_line_separator(y_offset=15) # Reduced space

    # 4. Footer
    draw_centered_text(lang_dict.get('thanks', 'Thank you'), fonts["small"], y_offset=font_small['height'])
    
    # We no longer call the extra feed dots to save paper.



def print_thermal_facture(data, calculate_only=False, hDC=None, theme='default', language='ar'):
    """
    Prints a detailed Facture or Acompte on a thermal printer.
    Includes items, custom notes, weight balances, and payments history.
    """
    if theme not in print_settings: theme = 'default'
    if language not in languages: language = 'ar'

    lang_dict = languages[language]
    direction = lang_dict.get('direction', 'ltr')
    theme_config = print_settings[theme]
    
    page_width_pixels = theme_config['page_width_pixels']
    center_x = theme_config['center_x']
    
    # هوامش ضيقة للطباعة الحرارية
    margin = 5
    line_spacing = 5
    bottom_margin = 15
    
    font_config = theme_config['fonts']
    font_title = font_config['title']
    font_large_bold = font_config['normal_bold']
    font_normal = font_config['normal']
    font_small = font_config['small']
    
    label_align = win32con.TA_RIGHT if direction == 'rtl' else win32con.TA_LEFT
    value_align = win32con.TA_LEFT if direction == 'rtl' else win32con.TA_RIGHT
    label_x = page_width_pixels - margin if direction == 'rtl' else margin
    value_x = margin if direction == 'rtl' else page_width_pixels - margin

    # استخراج البيانات الأساسية
    is_fully_paid = data.get('is_fully_paid', True)
    items = data.get('items', [])
    history = data.get('payments_history', [])
    currency = data.get('currency', 'DA')

    # --- Height Calculation Pass ---
    y_pos = margin
    def draw(height):
        nonlocal y_pos
        y_pos += height + line_spacing

    # Header
    draw(font_title['height']) # Shop Name
    if data.get('shopPhone'): draw(font_small['height'])
    draw(10) # Separator
    
    # Title & Info
    draw(font_large_bold['height']) # FACTURE or ACOMPTE
    draw(font_normal['height']) # Sale ID & Date
    draw(font_large_bold['height']) # Client Name
    draw(10) # Separator

    # Items
    for item in items:
        draw(font_large_bold['height']) # Item Name
        if item.get('custom_note'):
            draw(font_small['height']) # Note
        draw(font_normal['height']) # Qty/Weight & Line Total
        if not is_fully_paid:
            draw(font_small['height']) # Paid & Rest per item
        draw(5) # Small space between items

    draw(10) # Separator
    
    # Totals
    if data.get('show_discount', False):
        draw(font_normal['height']) # Total Brut
        draw(font_normal['height']) # Discount
    draw(font_title['height']) # NET A PAYER
    
    if not is_fully_paid:
        draw(font_large_bold['height']) # Total Paid
        draw(font_large_bold['height']) # Rest

    # Weight Balance
    if data.get('total_weight', 0) > 0:
        draw(10) # Separator
        draw(font_large_bold['height']) # Bilan Poids Title
        draw(font_normal['height']) # Paid Weight / Total Weight

    # History
    if history:
        draw(10) # Separator
        draw(font_large_bold['height']) # Historique Title
        for p in history:
            draw(font_normal['height']) # Date & Amount
            if float(p.get('weight', 0)) > 0:
                draw(font_small['height']) # Weight detail

    # Footer
    draw(15)
    draw(font_small['height']) # Policy/Thanks
    y_pos += bottom_margin

    if calculate_only:
        return y_pos

    # --- Actual Printing Pass ---
    fonts = {key: win32ui.CreateFont(val) for key, val in font_config.items()}
    y_pos = margin

    def draw_centered(text, font, y_offset=None):
        nonlocal y_pos
        hDC.SelectObject(font)
        hDC.SetTextAlign(win32con.TA_CENTER)
        hDC.TextOut(int(center_x), y_pos, text)
        y_pos += (y_offset or font_title['height']) + line_spacing

    def draw_line_sep(y_offset=10):
        nonlocal y_pos
        hDC.MoveTo((margin, y_pos))
        hDC.LineTo((page_width_pixels - margin, y_pos))
        y_pos += y_offset + line_spacing

    def draw_two_cols(col1, col2, font, height_val):
        nonlocal y_pos
        hDC.SelectObject(font)
        hDC.SetTextAlign(label_align)
        hDC.TextOut(label_x, y_pos, str(col1))
        hDC.SetTextAlign(value_align)
        hDC.TextOut(value_x, y_pos, str(col2))
        y_pos += height_val + line_spacing

    # 1. Header
    draw_centered(data.get('shopName', 'Mon Magasin'), fonts["title"])
    if data.get('shopPhone'):
        draw_centered(f"Tel: {data['shopPhone']}", fonts["small"], font_small['height'])
    draw_line_sep()

    # 2. Document Info
    doc_title = "FACTURE" if is_fully_paid else "VERSEMENT (ACOMPTE)"
    draw_centered(doc_title, fonts["normal_bold"], font_large_bold['height'])
    
    date_str = data.get('date', '')
    sale_id = data.get('sale_id', 0)
    draw_two_cols(f"N° {sale_id:05d}", date_str, fonts["normal"], font_normal['height'])
    draw_two_cols("Client:", data.get('client_name', 'Client Inconnu'), fonts["normal_bold"], font_large_bold['height'])
    draw_line_sep()

    # 3. Items
    for item in items:
        name = item.get('name', 'Article')
        draw_two_cols(name, "", fonts["normal_bold"], font_large_bold['height']) # Name on left
        
        if item.get('custom_note'):
            draw_two_cols(f"  {item['custom_note']}", "", fonts["small"], font_small['height'])
            
        is_weight = (item.get('item_type', 'WEIGHT') == 'WEIGHT')
        qty = float(item.get('cart_sold_weight', 0)) if is_weight else float(item.get('cart_sold_qty', 0))
        unit = "g" if is_weight else "pcs"
        line_total = float(item.get('cart_line_total', 0))
        
        draw_two_cols(f"  {qty:.2f} {unit}", f"{line_total:,.2f} {currency}", fonts["normal"], font_normal['height'])
        
        if not is_fully_paid:
            alloc = float(item.get('allocated_payment', 0))
            unpaid = line_total - alloc
            draw_two_cols(f"  Payé: {alloc:,.2f}", f"Reste: {unpaid:,.2f}", fonts["small"], font_small['height'])
        y_pos += 5

    draw_line_sep()

    # 4. Totals
    if data.get('show_discount', False):
        draw_two_cols("Total Brut:", f"{data.get('total_brut', 0):,.2f}", fonts["normal"], font_normal['height'])
        draw_two_cols("Remise:", f"{data.get('discount', 0):,.2f}", fonts["normal"], font_normal['height'])
        
    draw_two_cols("NET A PAYER:", f"{data.get('net', 0):,.2f} {currency}", fonts["title"], font_title['height'])
    
    if not is_fully_paid:
        draw_two_cols("Total Payé:", f"{data.get('paid', 0):,.2f}", fonts["normal_bold"], font_large_bold['height'])
        draw_two_cols("Reste à Payer:", f"{data.get('remainder', 0):,.2f}", fonts["normal_bold"], font_large_bold['height'])

    # 5. Weight Balance
    t_weight = data.get('total_weight', 0)
    if t_weight > 0:
        draw_line_sep()
        draw_centered("BILAN POIDS (الوزن المدفوع)", fonts["normal_bold"], font_large_bold['height'])
        p_weight = data.get('paid_weight_equiv', 0)
        draw_two_cols("Acquis / Total :", f"{p_weight:.2f}g / {t_weight:.2f}g", fonts["normal"], font_normal['height'])

    # 6. History
    if history:
        draw_line_sep()
        draw_centered("HISTORIQUE DES PAIEMENTS", fonts["normal_bold"], font_large_bold['height'])
        for p in history:
            d_str = str(p['payment_date'])[:16] # YYYY-MM-DD HH:MM
            amt = float(p['amount'])
            draw_two_cols(d_str, f"{amt:,.2f} {currency}", fonts["normal"], font_normal['height'])
            
            w = float(p.get('weight', 0))
            if w > 0:
                draw_two_cols("", f"(+ {w:.2f} g)", fonts["small"], font_small['height'])

    # 7. Footer
    draw_line_sep(15)
    policy = "Le produit n'est ni repris ni echangé" if is_fully_paid else "Recu de paiements partiels"
    draw_centered(policy, fonts["small"], font_small['height'])

    return y_pos



def print_thermal_bon_versement(data, calculate_only=False, hDC=None, theme='default', language='ar'):
    """
    Prints a Versement/Deposit receipt (either Global or tied to a Product) on a thermal printer.
    """
    if theme not in print_settings: theme = 'default'
    if language not in languages: language = 'ar'

    lang_dict = languages[language]
    direction = lang_dict.get('direction', 'ltr')
    theme_config = print_settings[theme]
    
    page_width_pixels = theme_config['page_width_pixels']
    center_x = theme_config['center_x']
    
    margin = 5
    line_spacing = 5
    bottom_margin = 15
    
    font_config = theme_config['fonts']
    font_title = font_config['title']
    font_large_bold = font_config['normal_bold']
    font_normal = font_config['normal']
    font_small = font_config['small']
    
    label_align = win32con.TA_RIGHT if direction == 'rtl' else win32con.TA_LEFT
    value_align = win32con.TA_LEFT if direction == 'rtl' else win32con.TA_RIGHT
    label_x = page_width_pixels - margin if direction == 'rtl' else margin
    value_x = margin if direction == 'rtl' else page_width_pixels - margin

    # استخراج البيانات الأساسية
    versements = data.get('versements', [])
    currency = data.get('currency', 'DA')
    is_product = 'product_name' in data  # للتمييز بين الدفعة الحرة ودفعة المنتج

    # --- Height Calculation Pass ---
    y_pos = margin
    def draw(height):
        nonlocal y_pos
        y_pos += height + line_spacing

    draw(font_title['height']) # Shop Name
    draw(10) # Separator
    
    draw(font_large_bold['height']) # BON DE VERSEMENT
    draw(font_normal['height']) # Date
    draw(font_large_bold['height']) # Client Name
    if data.get('phone'): draw(font_normal['height'])
    draw(10) # Separator

    if is_product:
        draw(font_normal['height']) # Product Name
        if data.get('custom_note'): draw(font_small['height'])
        if data.get('total_weight'): draw(font_normal['height'])
        draw(10)

    # Versements List
    draw(font_large_bold['height']) # Title Historique
    for v in versements:
        draw(font_normal['height']) # Date & Amount
        if is_product and float(v.get('weight', 0)) > 0:
            draw(font_small['height']) # Weight
        elif not is_product and float(v.get('used_amount', 0)) > 0:
            draw(font_small['height']) # Consumed
    
    draw(10) # Separator

    # Totals
    if is_product:
        draw(font_large_bold['height']) # Total Paid
        if data.get('total_paid_weight'): draw(font_normal['height'])
        if data.get('remainder_weight'): draw(font_normal['height'])
    else:
        draw(font_title['height']) # Total Available

    draw(15)
    draw(font_small['height']) # Footer
    y_pos += bottom_margin

    if calculate_only:
        return y_pos

    # --- Actual Printing Pass ---
    fonts = {key: win32ui.CreateFont(val) for key, val in font_config.items()}
    y_pos = margin

    def draw_centered(text, font, y_offset=None):
        nonlocal y_pos
        hDC.SelectObject(font)
        hDC.SetTextAlign(win32con.TA_CENTER)
        hDC.TextOut(int(center_x), y_pos, text)
        y_pos += (y_offset or font_title['height']) + line_spacing

    def draw_line_sep(y_offset=10):
        nonlocal y_pos
        hDC.MoveTo((margin, y_pos))
        hDC.LineTo((page_width_pixels - margin, y_pos))
        y_pos += y_offset + line_spacing

    def draw_two_cols(col1, col2, font, height_val):
        nonlocal y_pos
        hDC.SelectObject(font)
        hDC.SetTextAlign(label_align)
        hDC.TextOut(label_x, y_pos, str(col1))
        hDC.SetTextAlign(value_align)
        hDC.TextOut(value_x, y_pos, str(col2))
        y_pos += height_val + line_spacing

    # 1. Header
    draw_centered(data.get('shopName', 'Mon Magasin'), fonts["title"])
    draw_line_sep()

    # 2. Document Info
    doc_title = "RECU D'ACOMPTE" if is_product else "BON DE VERSEMENT"
    draw_centered(doc_title, fonts["normal_bold"], font_large_bold['height'])
    
    import datetime
    date_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    draw_two_cols("Date:", date_str, fonts["normal"], font_normal['height'])
    draw_two_cols("Client:", data.get('customer_name', 'Client Inconnu'), fonts["normal_bold"], font_large_bold['height'])
    if data.get('phone'):
        draw_two_cols("Tel:", data['phone'], fonts["normal"], font_normal['height'])
    draw_line_sep()

    # 3. Product Info (If Applicable)
    if is_product:
        draw_two_cols("Produit:", data.get('product_name', 'Article'), fonts["normal_bold"], font_large_bold['height'])
        if data.get('custom_note'):
            draw_two_cols(f"  {data['custom_note']}", "", fonts["small"], font_small['height'])
        
        tw = float(data.get('total_weight', 0))
        if tw > 0:
            draw_two_cols("Poids Total:", f"{tw:.2f} g", fonts["normal"], font_normal['height'])
        draw_line_sep()

    # 4. Versements Loop
    title_hist = "Historique Versements" if is_product else "Acomptes Disponibles"
    draw_centered(title_hist, fonts["normal_bold"], font_large_bold['height'])
    
    if not versements:
        draw_centered("- Aucun versement -", fonts["small"], font_small['height'])
    else:
        for v in versements:
            d_str = str(v['payment_date'])[:16]
            amt = float(v['amount'])
            
            if is_product:
                # عرض خاص بدفعات المنتجات
                draw_two_cols(d_str, f"{amt:,.2f} {currency}", fonts["normal"], font_normal['height'])
                w = float(v.get('weight', 0))
                if w > 0:
                    draw_two_cols("", f"+ {w:.2f} g", fonts["small"], font_small['height'])
            else:
                # عرض خاص بالدفعات الحرة (Global)
                rem = float(v.get('remaining_amount', amt))
                used = float(v.get('used_amount', 0))
                draw_two_cols(d_str, f"Reste: {rem:,.2f} DA", fonts["normal"], font_normal['height'])
                if used > 0:
                    draw_two_cols(f"  (Initial: {amt:,.0f})", f"Consommé: -{used:,.0f}", fonts["small"], font_small['height'])
            y_pos += 2

    draw_line_sep()

    # 5. Totals
    if is_product:
        draw_two_cols("Total Payé:", f"{data.get('total_paid', sum(float(v['amount']) for v in versements)):,.2f}", fonts["normal_bold"], font_large_bold['height'])
        
        p_weight = data.get('total_paid_weight', 0)
        r_weight = data.get('remainder_weight', 0)
        if p_weight > 0 or r_weight > 0:
            draw_two_cols("Poids Acquis:", f"{p_weight:.2f} g", fonts["normal"], font_normal['height'])
            draw_two_cols("Reste en Poids:", f"{r_weight:.2f} g", fonts["small"], font_small['height'])
    else:
        # إجمالي الدفعات المتوفرة (Global)
        tot_rem = sum(float(v.get('remaining_amount', 0)) for v in versements)
        draw_two_cols("TOTAL DISPONIBLE:", f"{tot_rem:,.2f} DA", fonts["title"], font_title['height'])

    # 6. Footer
    draw_line_sep(15)
    footer_text = "Paiements partiels du produit" if is_product else "Versements non consommes"
    draw_centered(footer_text, fonts["small"], font_small['height'])

    return y_pos


