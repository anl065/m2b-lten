@echo off
chcp 65001 >nul
cd /d "C:\Users\pc\.gemini\antigravity\scratch\m2bulten"
echo =======================================================
echo      ⚔️ M2MANŞET - GITHUB'A YÜKLEME ARACI ⚔️
echo =======================================================
echo.
echo Hedef Depo: https://github.com/anl065/m2b-lten.git
echo.
echo Kodlar GitHub'a gönderiliyor...
echo (Eğer tarayıcı açılırsa 'Authorize' / 'Sign in with browser' butonuna tıklayın)
echo.
git remote set-url origin https://github.com/anl065/m2b-lten.git
git push -u origin main

echo.
if %ERRORLEVEL% equ 0 (
    echo =======================================================
    echo [BAŞARILI] Tüm proje GitHub'a eksiksiz yüklendi!
    echo Adres: https://github.com/anl065/m2b-lten
    echo =======================================================
) else (
    echo.
    echo [UYARI] Eğer şifre / token sorarsa GitHub Token'ınızı yapıştırabilirsiniz.
)
echo.
pause
