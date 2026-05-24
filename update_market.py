"""
مقيّم — سكريبت تحديث بيانات السوق العقاري
==========================================
كيفية الاستخدام:
  python update_market.py

يقوم السكريبت بـ:
  1. قراءة market.json الحالي
  2. فتح صفحة هيئة العقار لتذكيرك بالتحديث
  3. السماح لك بتحديث أسعار الأحياء يدوياً
  4. حفظ market.json المحدَّث
  5. رفعه تلقائياً على GitHub
"""

import json
import os
import subprocess
import datetime
import webbrowser

MARKET_FILE = "market.json"
REGA_URL = "https://rega.gov.sa/الهيئة/التقارير/النشرات-والتقارير-الدورية/"

def load_market():
    with open(MARKET_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_market(data):
    data["generated_at"] = datetime.datetime.utcnow().isoformat() + "Z"
    now = datetime.datetime.utcnow()
    week = now.strftime("%Y-W%V")
    data["generated_week"] = week
    with open(MARKET_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"\n✅ تم حفظ market.json — {data['generated_at']}")

def update_district(data):
    districts = data["districts"]
    print("\n══════════════════════════════════════")
    print("  تحديث أسعار الأحياء")
    print("══════════════════════════════════════")
    print("اضغط Enter للإبقاء على السعر الحالي\n")

    for key, d in districts.items():
        current = d.get("pm2", 0)
        try:
            val = input(f"  {d['ar']} ({d['city']}) — الحالي: {current:,} ر.س/م²\n  الجديد: ")
            if val.strip():
                d["pm2"] = int(val.strip().replace(",", ""))

            yoy = input(f"  نمو سنوي % الحالي: {d.get('yoy',0)} → الجديد: ")
            if yoy.strip():
                d["yoy"] = float(yoy.strip())

            print()
        except ValueError:
            print("  ⚠️  قيمة غير صحيحة، تم الإبقاء على القديمة\n")

    return data

def git_push():
    print("\n══════════════════════════════════════")
    print("  رفع التحديثات على GitHub")
    print("══════════════════════════════════════")
    try:
        subprocess.run(["git", "add", "market.json"], check=True)
        msg = f"تحديث بيانات السوق — {datetime.date.today()}"
        subprocess.run(["git", "commit", "-m", msg], check=True)
        subprocess.run(["git", "push"], check=True)
        print("\n✅ تم الرفع بنجاح على GitHub!")
        print("📡 مقيّم سيستخدم البيانات الجديدة فوراً عند الفتح التالي.")
    except subprocess.CalledProcessError as e:
        print(f"\n⚠️  خطأ في Git: {e}")
        print("تأكد أنك داخل مجلد المستودع وأن Git مضبوط.")

def main():
    print("\n╔══════════════════════════════════════╗")
    print("║   مقيّم — تحديث بيانات السوق         ║")
    print("╚══════════════════════════════════════╝\n")

    # فتح هيئة العقار للمرجع
    open_rega = input("هل تريد فتح موقع هيئة العقار للاطلاع على أحدث البيانات؟ [y/n]: ")
    if open_rega.strip().lower() == 'y':
        webbrowser.open(REGA_URL)
        print("✅ تم فتح الموقع في المتصفح — راجع الأسعار ثم عد هنا.\n")
        input("اضغط Enter لبدء التحديث...")

    # تحميل وتحديث البيانات
    data = load_market()
    data = update_district(data)
    save_market(data)

    # رفع على GitHub
    push = input("\nهل تريد رفع التحديثات على GitHub الآن؟ [y/n]: ")
    if push.strip().lower() == 'y':
        git_push()

    print("\n🎉 انتهى التحديث! مقيّم يعمل بأحدث البيانات.")

if __name__ == "__main__":
    main()
