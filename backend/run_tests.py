import subprocess
import time
import sys
import requests
import signal
import os

def wait_for_server(url, timeout=30):
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    return False

def main():
    print("🚀 Démarrage du serveur FastAPI...")
    
    server_process = subprocess.Popen(
        [sys.executable, "main.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.path.dirname(os.path.abspath(__file__))
    )
    
    try:
        print("⏳ Attente du démarrage du serveur...")
        if wait_for_server("http://localhost:8000/api/health"):
            print("✅ Serveur démarré avec succès!\n")
            
            print("🧪 Lancement des tests...\n")
            test_process = subprocess.run(
                [sys.executable, "test_endpoints.py"],
                cwd=os.path.dirname(os.path.abspath(__file__))
            )
            
            return test_process.returncode
        else:
            print("❌ Le serveur n'a pas démarré dans le délai imparti")
            return 1
            
    finally:
        print("\n🛑 Arrêt du serveur...")
        server_process.send_signal(signal.SIGTERM)
        server_process.wait(timeout=5)
        print("✅ Serveur arrêté")

if __name__ == "__main__":
    sys.exit(main())
