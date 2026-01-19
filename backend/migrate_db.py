import sqlite3
import os

DATABASE_PATH = "sncf_monitor.db"

def migrate_database():
    if not os.path.exists(DATABASE_PATH):
        print("Base de données non trouvée, elle sera créée au démarrage")
        return
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT auth_type FROM users LIMIT 1")
        print("✓ La colonne auth_type existe déjà")
    except sqlite3.OperationalError:
        print("Migration: Ajout de la colonne auth_type...")
        cursor.execute("ALTER TABLE users ADD COLUMN auth_type TEXT DEFAULT 'email'")
        conn.commit()
        print("✓ Colonne auth_type ajoutée")
    
    try:
        cursor.execute("SELECT password_hash FROM users LIMIT 1")
        print("✓ La colonne password_hash existe déjà")
    except sqlite3.OperationalError:
        print("Migration: Ajout de la colonne password_hash...")
        cursor.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
        conn.commit()
        print("✓ Colonne password_hash ajoutée")
    
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    
    google_id_nullable = False
    for col in columns:
        if col[1] == 'google_id' and col[3] == 0:
            google_id_nullable = True
            break
    
    if not google_id_nullable:
        print("Migration: Modification de google_id pour le rendre optionnel...")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users_backup'")
        if cursor.fetchone():
            cursor.execute("DROP TABLE users_backup")
        
        cursor.execute("ALTER TABLE users RENAME TO users_backup")
        
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                google_id TEXT UNIQUE,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT,
                name TEXT,
                picture TEXT,
                auth_type TEXT DEFAULT 'email',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            INSERT INTO users (id, google_id, email, password_hash, name, picture, auth_type, created_at, last_login)
            SELECT id, google_id, email, password_hash, name, picture, 
                   COALESCE(auth_type, 'google'), created_at, last_login
            FROM users_backup
        ''')
        
        cursor.execute("DROP TABLE users_backup")
        conn.commit()
        print("✓ Structure de la table users mise à jour")
    else:
        print("✓ La table users a déjà la bonne structure")
    
    conn.close()
    print("\n✅ Migration terminée avec succès!")

if __name__ == "__main__":
    migrate_database()
