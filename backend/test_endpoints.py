import requests
import json

API_URL = "http://localhost:8000"

def test_stations_endpoint():
    print("=" * 60)
    print("TEST 1: Endpoint /api/stations - Recherche de gares")
    print("=" * 60)
    
    test_queries = ["nan", "nant", "par", "lyo", "mars"]
    
    for query in test_queries:
        print(f"\n🔍 Recherche avec label='{query}'")
        try:
            response = requests.get(f"{API_URL}/api/stations", params={"label": query}, timeout=10)
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if "stations" in data:
                    stations = data["stations"]
                    print(f"   ✅ Trouvé {len(stations)} gare(s)")
                    for station in stations[:3]:
                        print(f"      - {station['station']} ({station['codeStation']})")
                    if len(stations) > 3:
                        print(f"      ... et {len(stations) - 3} autre(s)")
                else:
                    print(f"   ⚠️  Réponse: {data}")
            else:
                print(f"   ❌ Erreur: {response.text[:200]}")
        except Exception as e:
            print(f"   ❌ Exception: {e}")

def test_search_trains_endpoint():
    print("\n" + "=" * 60)
    print("TEST 2: Endpoint /api/search - Recherche de trains")
    print("=" * 60)
    
    test_cases = [
        {
            "origin": "FRPNO",
            "destination": "FRLYS",
            "departure_date": "2026-02-01T00:00:00.000Z",
            "time_start": "08:00",
            "time_end": "20:00"
        },
        {
            "origin": "FRNTE",
            "destination": "FRPNO",
            "departure_date": "2026-02-15T00:00:00.000Z",
            "time_start": "06:00",
            "time_end": "12:00"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🚄 Test {i}: {test_case['origin']} → {test_case['destination']}")
        print(f"   Date: {test_case['departure_date'][:10]}")
        print(f"   Horaires: {test_case['time_start']} - {test_case['time_end']}")
        
        try:
            response = requests.post(
                f"{API_URL}/api/search",
                params=test_case,
                timeout=10
            )
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Total trains: {data.get('total', 0)}")
                print(f"   ✅ Trains filtrés: {data.get('filtered', 0)}")
                
                trains = data.get('trains', [])
                if trains:
                    print(f"\n   Premiers trains trouvés:")
                    for train in trains[:2]:
                        print(f"      - Train {train['num']} ({train['type']})")
                        print(f"        Départ: {train['dep']} | Arrivée: {train['arr']}")
                        print(f"        Places: {train['count']}")
                else:
                    print("   ℹ️  Aucun train trouvé pour ces critères")
            else:
                print(f"   ❌ Erreur: {response.text[:200]}")
        except Exception as e:
            print(f"   ❌ Exception: {e}")

def test_health_endpoint():
    print("\n" + "=" * 60)
    print("TEST 3: Endpoint /api/health - Santé de l'API")
    print("=" * 60)
    
    try:
        response = requests.get(f"{API_URL}/api/health", timeout=5)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Status: {data.get('status')}")
            print(f"✅ Monitors actifs: {data.get('active_monitors', 0)}")
        else:
            print(f"❌ Erreur: {response.text}")
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    print("\n🧪 TESTS DES ENDPOINTS API SNCF MAX JEUNE")
    print("=" * 60)
    
    test_health_endpoint()
    test_stations_endpoint()
    test_search_trains_endpoint()
    
    print("\n" + "=" * 60)
    print("✅ TESTS TERMINÉS")
    print("=" * 60)
