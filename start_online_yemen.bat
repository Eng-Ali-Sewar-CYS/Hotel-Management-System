@echo off
REM بدائل لـ ngrok للدول المحظور فيها ngrok - Windows
REM Alternatives to ngrok for blocked countries - Yemen friendly

echo ================================================
echo         بدائل لـ ngrok
echo    مناسب للدول المحظور فيها ngrok
echo ================================================
echo.
echo الخيارات المتاحة:
echo 1. LocalTunnel (مجاني - يحتاج pip install localtunnel)
echo 2. Serveo (مجاني - يستخدم SSH)
echo 3. Cloudflare Tunnel (مجاني - يحتاج تحميل)
echo 4. Playit.gg (مجاني - domain ثابت - الأفضل!)
echo 5. VPS رخيص (Contabo - 4.99$ شهرياً)
echo.

set /p choice="اختر الطريقة (1-4): "

if "%choice%"=="1" goto localtunnel
if "%choice%"=="2" goto serveo
if "%choice%"=="3" goto cloudflare
if "%choice%"=="4" goto playit
if "%choice%"=="5" goto vps

echo ❌ اختيار غير صحيح
pause
exit /b 1

:localtunnel
echo.
echo 🌐 تشغيل LocalTunnel...
echo 💡 تأكد من تثبيت localtunnel: pip install localtunnel
echo.
echo 🚀 شغل الخادم أولاً في terminal آخر:
echo    python run.py
echo.
echo 📝 ثم شغل هذا الأمر:
echo    lt --port 5000
echo.
echo 🔗 انسخ الـ URL عندما يظهر
echo 📱 ثم حدث التطبيق: python update_android_url.py [URL]
goto end

:serveo
echo.
echo 🌐 تشغيل Serveo...
echo 💡 يستخدم SSH المدمج (لا يحتاج تثبيت إضافي)
echo.
echo 🚀 شغل الخادم أولاً في terminal آخر:
echo    python run.py
echo.
echo 📝 ثم شغل هذا الأمر:
echo    ssh -R 80:localhost:5000 serveo.net
echo.
echo 🔗 انسخ الـ URL عندما يظهر
echo 📱 ثم حدث التطبيق: python update_android_url.py [URL]
goto end

:cloudflare
echo.
echo 🌐 تشغيل Cloudflare Tunnel...
echo 💡 تحتاج تحميل cloudflared من موقع Cloudflare
echo.
echo 📥 رابط التحميل:
echo    https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/tunnel-guide
echo.
echo 🚀 شغل الخادم أولاً في terminal آخر:
echo    python run.py
echo.
echo 📝 ثم شغل هذا الأمر:
echo    cloudflared tunnel --url http://localhost:5000
echo.
echo 🔗 انسخ الـ URL عندما يظهر
echo 📱 ثم حدث التطبيق: python update_android_url.py [URL]
goto end

:playit
echo.
echo 🎮 إعداد Playit.gg (الأفضل والأسهل!)
echo 💡 مجاني تماماً مع domain ثابت
echo.
echo 📥 حمل البرنامج من:
echo    https://playit.gg/download
echo.
echo 🚀 شغل الخادم أولاً في terminal آخر:
echo    python run.py
echo.
echo 📝 ثم:
echo    1. شغل برنامج Playit.gg
echo    2. اضغط "Add Tunnel"
echo    3. اختر "Local TCP" وأدخل المنفذ 5000
echo    4. انسخ الـ URL الذي يظهر
echo.
echo 🔗 بعد نسخ الـ URL:
echo    python update_android_url.py [URL]
echo.
echo ✅ مميزات Playit.gg:
echo    - مجاني تماماً
echo    - domain ثابت لا يتغير
echo    - يعمل في اليمن بدون مشاكل
echo    - لا يحتاج VPN
echo    - سرعة ممتازة
goto end

:vps
echo.
echo 🏗️ إعداد VPS رخيص (Contabo - 4.99$ شهرياً)
echo 💡 الأفضل للاستخدام طويل الأمد
echo.
echo 📖 اقرأ الدليل:
echo    type VPS_SETUP_GUIDE.md
echo.
echo 🌐 الموقع:
echo    https://contabo.com
echo.
echo 💰 التكلفة: 4.99$ شهرياً
echo ✅ مناسب لليمن وغير محظور
echo ⚡ سريع وموثوق
goto end

:end
echo.
echo 🎯 بعد الحصول على URL:
echo    1. شغل: python update_android_url.py [URL]
echo    2. أعد بناء التطبيق: cd hotel_android_java && ./gradlew build
echo    3. اختبر: python test_online_connection.py [URL]
echo.
echo 🎉 تطبيقك سيعمل عبر الإنترنت!
echo.
pause
