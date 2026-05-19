@echo off
:: ============================================================
:: FakeGuard - Script de démarrage rapide (Windows + WampServer)
:: Double-cliquez pour démarrer le projet
:: ============================================================

title FakeGuard - Démarrage

echo.
echo  =========================================
echo   🛡️  FakeGuard - Démarrage du système
echo  =========================================
echo.

:: Vérifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python non trouvé. Installez Python 3.10+ depuis python.org
    pause
    exit /b 1
)

:: Vérifier Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js non trouvé. Installez Node.js 18+ depuis nodejs.org
    pause
    exit /b 1
)

echo ✅ Python et Node.js détectés
echo.

:: Vérifier si WampServer est actif
netstat -an | find ":3306" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  MySQL (WampServer) ne semble pas actif.
    echo    Démarrez WampServer et attendez l'icône verte.
    pause
)

:: ── BACKEND ──────────────────────────────────────
echo 🔧 Configuration du backend Django...
cd backend

:: Créer venv si nécessaire
if not exist "venv\" (
    echo    Création de l'environnement virtuel...
    python -m venv venv
)

:: Activer venv
call venv\Scripts\activate.bat

:: Installer dépendances
echo    Installation des dépendances Python...
pip install -r requirements.txt -q

:: Copier .env si pas existant
if not exist ".env" (
    copy .env.example .env
    echo.
    echo ⚠️  Fichier .env créé. Configurez votre token Apify dans backend\.env
    echo.
)

:: Migrations
echo    Exécution des migrations Django...
python manage.py makemigrations authentication content_analysis --no-input -q
python manage.py migrate --no-input -q

:: Créer admin
echo    Création du compte admin...
python manage.py create_admin 2>nul

:: Données démo
echo    Insertion des données de démonstration...
python manage.py seed_demo_data 2>nul

:: Démarrer Django en arrière-plan
echo.
echo 🚀 Démarrage du serveur Django sur http://localhost:8000 ...
start "FakeGuard Backend" cmd /k "venv\Scripts\activate.bat && python manage.py runserver"

cd ..

:: ── FRONTEND ─────────────────────────────────────
echo.
echo ⚛️  Configuration du frontend React...
cd frontend

:: Installer dépendances npm
echo    Installation des dépendances Node.js...
npm install --silent

:: Démarrer React
echo.
echo 🚀 Démarrage du frontend React sur http://localhost:3000 ...
start "FakeGuard Frontend" cmd /k "npm start"

cd ..

:: ── TERMINÉ ──────────────────────────────────────
echo.
echo  =========================================
echo   ✅ FakeGuard démarré avec succès !
echo  =========================================
echo.
echo   📱 Interface : http://localhost:3000
echo   🔌 API       : http://localhost:8000/api/v1/
echo   📊 Admin     : http://localhost:8000/admin/
echo.
echo   🔑 Identifiants par défaut :
echo      Email    : admin@fakeguard.mr
echo      Password : admin123
echo.
echo   ⚠️  N'oubliez pas de configurer votre token Apify !
echo.
pause
