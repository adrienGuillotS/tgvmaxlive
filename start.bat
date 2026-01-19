@echo off
echo 🚀 Démarrage de SNCF Max Jeune Monitor
echo.

REM Vérifier si les dépendances backend sont installées
if not exist "backend\venv" (
    echo 📦 Installation des dépendances backend...
    cd backend
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
    cd ..
)

REM Vérifier si les dépendances frontend sont installées
if not exist "frontend\node_modules" (
    echo 📦 Installation des dépendances frontend...
    cd frontend
    npm install
    cd ..
)

REM Vérifier si le fichier .env existe
if not exist "backend\.env" (
    echo ⚠️  Fichier .env manquant!
    echo Copie de .env.example vers .env...
    copy backend\.env.example backend\.env
    echo ⚠️  Veuillez configurer backend\.env avec vos identifiants avant de continuer.
    pause
    exit
)

echo.
echo ✅ Tout est prêt!
echo.
echo Démarrage du backend sur http://localhost:8000
echo Démarrage du frontend sur http://localhost:3000
echo.

REM Démarrer le backend
start "Backend API" cmd /k "cd backend && venv\Scripts\activate && python main.py"

REM Attendre que le backend démarre
timeout /t 3 /nobreak

REM Démarrer le frontend
start "Frontend React" cmd /k "cd frontend && npm start"

echo.
echo 🎉 Application démarrée!
echo.
echo Pour arrêter l'application, fermez les fenêtres du backend et frontend
pause
