#!/bin/bash

echo "🚀 Démarrage de SNCF Max Jeune Monitor"
echo ""

# Vérifier si les dépendances backend sont installées
if [ ! -d "backend/venv" ]; then
    echo "📦 Installation des dépendances backend..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
fi

# Vérifier si les dépendances frontend sont installées
if [ ! -d "frontend/node_modules" ]; then
    echo "📦 Installation des dépendances frontend..."
    cd frontend
    npm install
    cd ..
fi

# Vérifier si le fichier .env existe
if [ ! -f "backend/.env" ]; then
    echo "⚠️  Fichier .env manquant!"
    echo "Copie de .env.example vers .env..."
    cp backend/.env.example backend/.env
    echo "⚠️  Veuillez configurer backend/.env avec vos identifiants avant de continuer."
    exit 1
fi

echo ""
echo "✅ Tout est prêt!"
echo ""
echo "Démarrage du backend sur http://localhost:8000"
echo "Démarrage du frontend sur http://localhost:3000"
echo ""

# Démarrer le backend en arrière-plan
cd backend
source venv/bin/activate
python main.py &
BACKEND_PID=$!
cd ..

# Attendre que le backend démarre
sleep 3

# Démarrer le frontend
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo ""
echo "🎉 Application démarrée!"
echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo ""
echo "Pour arrêter l'application, appuyez sur Ctrl+C"

# Attendre que l'utilisateur arrête
wait
