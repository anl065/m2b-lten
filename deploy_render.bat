@echo off
chcp 65001 >nul
echo ========================================================
echo        ⚔️ M2MANŞET - RENDER.COM 1-TIKLA YAYINLAMA ⚔️
echo ========================================================
echo.
echo Bu araç projenizi GitHub'a yükleyerek Render.com üzerinde
echo %100 ÜCRETSİZ olarak hemen yayına açmanızı sağlar.
echo.
set /p REPO_URL="GitHub Repository URL'nizi yapıştırın (Örn: https://github.com/adiniz/m2manset.git): "

if "%REPO_URL%"=="" (
    echo [HATA] Bir GitHub URL'si girmediniz!
    pause
    exit /b
)

echo.
echo [1/3] Git remote ayarlanıyor...
git remote remove origin 2>nul
git remote add origin %REPO_URL%
git branch -M main

echo [2/3] Dosyalar GitHub'a yükleniyor...
git push -u origin main

echo.
echo [3/3] Render.com açılıyor...
start https://dashboard.render.com/select-repo?type=web

echo.
echo ========================================================
echo [BAŞARILI] Kodlar GitHub'a yüklendi!
echo Render ekranında deponuzu seçip 'Apply' butonuna basmanız yeterlidir.
echo render.yaml sayesinde tüm ayarlar otomatik yapılandırılacaktır.
echo ========================================================
pause
