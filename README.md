# 🚄 SNCF Max Jeune Monitor

Application full-stack pour rechercher et surveiller les places disponibles SNCF Max Jeune avec notifications par email/SMS.

## 🏗️ Architecture

```
maw_planner/
├── backend/              # API FastAPI
│   ├── models/          # Schémas Pydantic
│   ├── crud/            # Opérations base de données
│   ├── services/        # Logique métier
│   ├── routes/          # Endpoints API
│   ├── database.py      # Configuration SQLite
│   ├── auth.py          # JWT utilities
│   └── main_new.py      # Point d'entrée
└── frontend/            # Application React
    ├── src/
    │   ├── components/  # Composants React
    │   ├── Login.js     # Page de connexion
    │   └── App.js       # Application principale
    └── public/
```

## ✨ Fonctionnalités

- 🔍 **Recherche de trains** : Recherche en temps réel des trains disponibles
- 🔔 **Alertes personnalisées** : Notifications email/SMS quand un train est disponible
- 🔐 **Authentification dual** : Connexion via email/password ou Google OAuth
- 👤 **Gestion utilisateurs** : Chaque utilisateur gère ses propres alertes
- 📊 **Monitoring actif** : Vérification automatique toutes les 3 minutes

## 🚀 Installation

### Backend

```bash
cd backend
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## ⚙️ Configuration

Créez un fichier `.env` dans le dossier `backend/` :

```env
# Email (Gmail)
SENDER_EMAIL=votre_email@gmail.com
SENDER_PASSWORD=votre_mot_de_passe_app
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# SMS (Twilio)
TWILIO_ACCOUNT_SID=votre_account_sid
TWILIO_AUTH_TOKEN=votre_auth_token
TWILIO_PHONE_NUMBER=+33123456789

# Google OAuth
GOOGLE_CLIENT_ID=votre_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=votre_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
FRONTEND_URL=http://localhost:3000

# JWT
JWT_SECRET_KEY=votre_secret_key_super_securise
```

## 🎯 Lancement

### Backend
```bash
cd backend
python main_new.py
```
API disponible sur `http://localhost:8000`

### Frontend
```bash
cd frontend
npm start
```
Application disponible sur `http://localhost:3000`

## 📡 API Endpoints

### Authentification
- `POST /auth/register` - Inscription
- `POST /auth/login` - Connexion
- `GET /auth/google/login` - OAuth Google
- `GET /auth/me` - Infos utilisateur

### Recherche
- `POST /api/search` - Rechercher des trains
- `GET /api/stations` - Rechercher des gares

### Monitoring
- `POST /api/monitor/start` - Démarrer une alerte
- `DELETE /api/monitor/stop/{id}` - Arrêter une alerte
- `GET /api/monitor/status` - Statut des alertes

## 🗄️ Base de données

SQLite avec 2 tables :
- **users** : Utilisateurs (email/password ou Google OAuth)
- **monitors** : Alertes de monitoring liées aux utilisateurs

## 🛠️ Stack technique

**Backend:**
- FastAPI
- SQLite
- JWT (python-jose)
- bcrypt
- Twilio (SMS)
- SMTP (Email)

**Frontend:**
- React
- Axios
- Lucide Icons
- CSS moderne

## 📝 Utilisation

1. Créer un compte (email/password ou Google)
2. Rechercher des trains disponibles
3. Si aucun train ne convient, configurer une alerte
4. Recevoir une notification quand un train est disponible

## 🔒 Sécurité

- Mots de passe hashés avec bcrypt
- Authentification JWT
- Routes protégées
- CORS configuré
- Variables sensibles dans .env (non versionnées)
