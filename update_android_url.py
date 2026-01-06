#!/usr/bin/env python3
"""
تحديث URL الخادم في التطبيق الأندرويد
Update Android App Server URL
"""

import sys
import re
from pathlib import Path

def update_server_url(new_url):
    """تحديث URL الخادم في Config.java"""
    config_file = Path("hotel_android_java/app/src/main/java/com/hotel/guestapp/network/Config.java")

    if not config_file.exists():
        print("❌ ملف Config.java غير موجود")
        return False

    # قراءة المحتوى الحالي
    content = config_file.read_text(encoding='utf-8')

    # التأكد من صحة URL
    if not new_url.startswith(('http://', 'https://')):
        new_url = f"https://{new_url}"
    
    # ضمان وجود / في نهاية الرابط
    if not new_url.endswith('/'):
        new_url = f"{new_url}/"

    # تحديث CLOUDFLARE_URL
    pattern = r'public static final String CLOUDFLARE_URL = ".*?";'
    replacement = f'public static final String CLOUDFLARE_URL = "{new_url}";'

    if re.search(pattern, content):
        content = re.sub(pattern, replacement, content)
        config_file.write_text(content, encoding='utf-8')
        print(f"✅ تم تحديث URL الخادم للأندرويد إلى: {new_url}")
        return True
    else:
        print("⚠️ لم يتم العثور على متغير CLOUDFLARE_URL في الملف")
        return False

def main():
    print("🔧 تحديث URL الخادم في التطبيق الأندرويد")
    print("=" * 50)

    if len(sys.argv) > 1:
        new_url = sys.argv[1]
    else:
        new_url = input("أدخل URL الخادم الجديد (مثلاً https://xyz.trycloudflare.com): ").strip()

    if not new_url:
        print("❌ لم يتم إدخال رابط")
        return

    if update_server_url(new_url):
        print("\n📱 الخطوات التالية:")
        print("1. افتح مشروع الأندرويد في Android Studio")
        print("2. انتظر مزامنة Gradle")
        print("3. شغل التطبيق")
        print("\n🎉 جاهز للاستخدام عبر الإنترنت!")
    else:
        print("❌ فشل في التحديث")

if __name__ == "__main__":
    main()
