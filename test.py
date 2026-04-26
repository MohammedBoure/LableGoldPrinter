import win32print
from utils import calculate_and_print

# تأكد من استدعاء الدوال الجديدة من ملف الطباعة الخاص بك
from print_functions import (
    print_thermal_facture, 
    print_thermal_bon_versement
)

def run_print_test():
    """
    Test printing various thermal receipts (Facture, Acompte, Bon de Versement)
    """
    print("--- بدء اختبار الطباعة الحرارية ---")

    # ==========================================
    # 1. حالة: فاتورة نهائية مدفوعة بالكامل
    # ==========================================
    facture_data = {
        "shopName": "مجوهرات الأناقة",
        "shopPhone": "0555 12 34 56",
        "date": "2026-03-24 10:45",
        "sale_id": 1024,
        "client_name": "محمد عبد الله",
        "is_fully_paid": True,
        "show_discount": True,
        "currency": "DA",
        "items": [
            {
                "name": "خاتم ذهب عيار 18",
                "custom_note": "تصميم مخصص",
                "item_type": "WEIGHT",
                "cart_sold_weight": 5.25,
                "cart_line_total": 52500,
                "allocated_payment": 52500
            },
            {
                "name": "علبة هدايا قطيفة",
                "item_type": "QTY",
                "cart_sold_qty": 1,
                "cart_line_total": 1500,
                "allocated_payment": 1500
            }
        ],
        "total_brut": 56000,
        "discount": 2000,
        "net": 54000,
        "paid": 54000,
        "remainder": 0,
        "total_weight": 5.25
    }

    # ==========================================
    # 2. حالة: فاتورة غير مكتملة الدفع (Acompte) مع سجل دفعات
    # ==========================================
    acompte_facture_data = {
        "shopName": "مجوهرات الأناقة",
        "shopPhone": "0555 12 34 56",
        "date": "2026-03-24 11:00",
        "sale_id": 1025,
        "client_name": "أحمد خليل",
        "is_fully_paid": False,
        "show_discount": False,
        "currency": "DA",
        "items": [
            {
                "name": "سلسلة ذهب حبل",
                "item_type": "WEIGHT",
                "cart_sold_weight": 10.0,
                "cart_line_total": 100000,
                "allocated_payment": 40000
            }
        ],
        "net": 100000,
        "paid": 40000,
        "remainder": 60000,
        "total_weight": 10.0,
        "paid_weight_equiv": 4.0,
        "payments_history": [
            {"payment_date": "2026-03-20 14:00", "amount": 20000, "weight": 2.0},
            {"payment_date": "2026-03-24 11:00", "amount": 20000, "weight": 2.0}
        ]
    }

    # ==========================================
    # 3. حالة: وصل دفعة مسبقة (حر / أمانة) غير مرتبط بمنتج
    # ==========================================
    versement_global_data = {
        "shopName": "مجوهرات الأناقة",
        "customer_name": "سعاد حسن",
        "phone": "0666 98 76 54",
        "currency": "DA",
        "versements": [
            {"payment_date": "2026-03-10 09:30", "amount": 50000, "remaining_amount": 20000, "used_amount": 30000},
            {"payment_date": "2026-03-24 11:15", "amount": 10000, "remaining_amount": 10000, "used_amount": 0}
        ]
    }

    # ==========================================
    # 4. حالة: وصل دفعة مرتبط بمنتج معين
    # ==========================================
    versement_produit_data = {
        "shopName": "مجوهرات الأناقة",
        "customer_name": "كريم مصطفى",
        "product_name": "طقم ذهب عيار 21",
        "custom_note": "حجز لشهر العيد",
        "total_weight": 25.5,
        "currency": "DA",
        "versements": [
            {"payment_date": "2026-03-01 10:00", "amount": 100000, "weight": 10.0},
            {"payment_date": "2026-03-24 11:30", "amount": 50000, "weight": 5.0}
        ],
        "total_paid": 150000,
        "total_paid_weight": 15.0,
        "remainder_weight": 10.5
    }

    # ---------------------------------------------------------
    # إعداد الطابعة
    # ---------------------------------------------------------
    try:
        printer_name = win32print.GetDefaultPrinter()
        print(f"🖨️ Target Printer: {printer_name}")
    except Exception:
        print("❌ لم يتم العثور على طابعة. يرجى تعيين طابعة افتراضية.")
        return

    # ---------------------------------------------------------
    # إرسال أوامر الطباعة (يمكنك تعليق الحالات التي لا تريد طباعتها الآن)
    # ---------------------------------------------------------
    tests_to_run = [
        ("Facture Finale", facture_data, print_thermal_facture),
        ("Facture Acompte", acompte_facture_data, print_thermal_facture),
        ("Bon Versement Global", versement_global_data, print_thermal_bon_versement),
        ("Bon Versement Produit", versement_produit_data, print_thermal_bon_versement)
    ]

    for test_name, data, print_func in tests_to_run:
        print(f"\nجاري طباعة اختبار: {test_name}...")
        try:
            calculate_and_print(
                data=data,
                print_function=print_func,
                doc_name=f"GoldShop_Test_{test_name.replace(' ', '_')}",
                printer_name=printer_name,
                theme="default",
                language="ar"
            )
            print(f"✅ تم إرسال '{test_name}' بنجاح!")
        except Exception as e:
            print(f"❌ فشل طباعة '{test_name}': {e}")

    print("\n--- انتهى الاختبار ---")


if __name__ == "__main__":
    run_print_test()