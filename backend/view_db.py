import sqlite3
import json
from datetime import datetime

DATABASE_PATH = "sncf_monitor.db"

def view_database():
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        print("=" * 80)
        print("📊 CONTENU DE LA BASE DE DONNÉES")
        print("=" * 80)
        
        print("\n👥 TABLE USERS:")
        print("-" * 80)
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        
        if users:
            for user in users:
                print(f"\nID: {user['id']}")
                print(f"  Email: {user['email']}")
                print(f"  Nom: {user['name']}")
                print(f"  Type d'auth: {user['auth_type']}")
                print(f"  Google ID: {user['google_id'] or 'N/A'}")
                print(f"  Photo: {user['picture'] or 'N/A'}")
                print(f"  Créé le: {user['created_at']}")
                print(f"  Dernière connexion: {user['last_login']}")
        else:
            print("  Aucun utilisateur")
        
        print("\n" + "=" * 80)
        print("🔔 TABLE MONITORS:")
        print("-" * 80)
        cursor.execute("SELECT * FROM monitors")
        monitors = cursor.fetchall()
        
        if monitors:
            for monitor in monitors:
                print(f"\nID: {monitor['id']}")
                print(f"  User ID: {monitor['user_id']}")
                print(f"  Origine: {monitor['origin']} ({monitor['origin_code']})")
                print(f"  Destination: {monitor['destination']} ({monitor['destination_code']})")
                print(f"  Dates: {monitor['dates']}")
                print(f"  Horaires: {monitor['time_start']} - {monitor['time_end']}")
                print(f"  Notification: {monitor['notification_type']}")
                print(f"  Email: {monitor['email'] or 'N/A'}")
                print(f"  Téléphone: {monitor['phone'] or 'N/A'}")
                print(f"  Statut: {monitor['status']}")
                print(f"  Créé le: {monitor['created_at']}")
        else:
            print("  Aucun monitor")
        
        print("\n" + "=" * 80)
        print(f"📈 STATISTIQUES:")
        print("-" * 80)
        cursor.execute("SELECT COUNT(*) as count FROM users")
        user_count = cursor.fetchone()['count']
        print(f"  Total utilisateurs: {user_count}")
        
        cursor.execute("SELECT COUNT(*) as count FROM users WHERE auth_type = 'email'")
        email_users = cursor.fetchone()['count']
        print(f"  Utilisateurs email: {email_users}")
        
        cursor.execute("SELECT COUNT(*) as count FROM users WHERE auth_type = 'google'")
        google_users = cursor.fetchone()['count']
        print(f"  Utilisateurs Google: {google_users}")
        
        cursor.execute("SELECT COUNT(*) as count FROM monitors WHERE status = 'active'")
        active_monitors = cursor.fetchone()['count']
        print(f"  Monitors actifs: {active_monitors}")
        
        cursor.execute("SELECT COUNT(*) as count FROM monitors WHERE status = 'stopped'")
        stopped_monitors = cursor.fetchone()['count']
        print(f"  Monitors arrêtés: {stopped_monitors}")
        
        print("\n" + "=" * 80)
        
        conn.close()
        
    except sqlite3.OperationalError as e:
        print(f"❌ Erreur: {e}")
        print("La base de données n'existe pas encore ou a une structure différente.")
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")

if __name__ == "__main__":
    view_database()
