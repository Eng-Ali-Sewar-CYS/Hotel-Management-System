@echo off
REM سكريبت تشغيل الخادم عبر الإنترنت - Windows
REM Online Server Startup Script

echo ================================================
echo         نظام إدارة الفنادق الفاخر
echo     تشغيل الخادم عبر الإنترنت
echo ================================================
echo.

REM فحص إذا كان Python مثبت
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت
    echo قم بتحميله من: https://python.org
    pause
    exit /b 1
)

REM فحص إذا كان ngrok مثبت
ngrok version >nul 2>&1
if errorlevel 1 (
    echo ❌ ngrok غير مثبت
    echo قم بتحميله من: https://ngrok.com/download
    echo ثم أضفه إلى PATH
    pause
    exit /b 1
)

echo 🚀 تشغيل خادم Flask...
start "Hotel Server" cmd /c "python run.py"

echo ⏳ انتظار تشغيل الخادم...
timeout /t 3 /nobreak >nul

echo 🌐 تشغيل ngrok...
start "ngrok" cmd /c "ngrok http 5000"

echo ⏳ انتظار تشغيل ngrok...
timeout /t 5 /nobreak >nul

echo.
echo ✅ الخادم يعمل الآن!
echo.
echo 🌐 لمعرفة URL العام:
echo    افتح المتصفح على: http://localhost:4040
echo.
echo 📱 لتحديث التطبيق الأندرويد:
echo    1. انسخ الـ URL من ngrok
echo    2. شغل: python update_android_url.py [URL]
echo    3. أعد بناء التطبيق
echo.
echo 🛑 لإيقاف الخادم: أغلق النوافذ المفتوحة
echo.

REM الحفاظ على النافذة مفتوحة
pause
