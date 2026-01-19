import requests
from typing import Dict, List

def get_sncf_headers() -> Dict:
    return {
        "accept": "application/json",
        "accept-language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "content-type": "application/json",
        "origin": "https://www.maxjeune-tgvinoui.sncf",
        "referer": "https://www.maxjeune-tgvinoui.sncf/",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }

def get_sncf_cookies() -> Dict:
    return {
        "didomi_token": "eyJ1c2VyX2lkIjoiMTkzYzQwZDgtNGQyNS02ZmY3LWI3YzYtZjA3YTNmMjI5ZjQ3IiwiY3JlYXRlZCI6IjIwMjUtMDEtMTdUMTM6MjU6NTguNzU3WiIsInVwZGF0ZWQiOiIyMDI1LTAxLTE3VDEzOjI1OjU4Ljc1N1oiLCJ2ZW5kb3JzIjp7ImVuYWJsZWQiOlsiZ29vZ2xlIiwiYzpsaW5rZWRpbi1tYXJrZXRpbmctc29sdXRpb25zIiwiYzp0aWt0b2siLCJjOmFtYXpvbmFkcy1IaUdSaVlpRyIsImM6aG90amFyIiwiYzp5YW5kZXhtZXRyaWNhLVRuRGlOQW5VIiwiYzpzZW5kaW5ibHVlLVZpOGlOOGdOIiwiYzphYnRhc3R5LWJpQVlBNGdOIiwiYzpjcml0ZW8iLCJjOmJpbmctNEtBQzR6Z1AiLCJjOmFwcHNmbHllci1KaUVqRWlnUCIsImM6YWRvcm9tZS1HRkxBRVRpRyIsImM6YWRvYmUtRXlMQUVUaUciLCJjOmNvbnRlbnRzcXVhcmUtQTRpQUVUaUciLCJjOmdvb2dsZWFuYS00Q2lBRVRpRyIsImM6bWljcm9zb2Z0YWQtRVlpQUVUaUciXX0sInB1cnBvc2VzIjp7ImVuYWJsZWQiOlsiZGV2aWNlX2NoYXJhY3RlcmlzdGljcyIsImFuYWx5dGljcyIsImdlb2xvY2F0aW9uX2RhdGEiXX0sInZlbmRvcnNfbGkiOnsiZW5hYmxlZCI6WyJnb29nbGUiLCJjOmxpbmtlZGluLW1hcmtldGluZy1zb2x1dGlvbnMiXX0sInZlcnNpb24iOjJ9",
        "euconsent-v2": "CPxWFUAPxWFUAAHABBFRDZCgAAAAAAAAAAAAAAAAAAAA.YAAAAAAAAAAA",
        "auth": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9",
        "datadome": "7F0B3F3E3E3E3E3E3E3E3E3E3E3E3E3E",
        "_dd_s": "rum=0&expire=1737127558757"
    }

def search_trains(origin: str, destination: str, departure_date: str) -> Dict:
    url = "https://www.maxjeune-tgvinoui.sncf/api/public/refdata/search-freeplaces-proposals"
    
    params = {
        "origin": origin,
        "destination": destination,
        "outwardDate": departure_date
    }
    
    headers = get_sncf_headers()
    cookies = get_sncf_cookies()
    
    try:
        response = requests.get(url, params=params, headers=headers, cookies=cookies, timeout=10)
        if response.status_code == 200:
            return {"success": True, "data": response.json().get('proposals', [])}
        else:
            return {
                "success": False, 
                "error": f"API SNCF erreur {response.status_code}", 
                "details": response.text[:200]
            }
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Timeout: L'API SNCF ne répond pas"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Erreur de connexion à l'API SNCF"}
    except Exception as e:
        return {"success": False, "error": f"Erreur inattendue: {str(e)}"}

def search_stations(label: str = "") -> Dict:
    url = "https://www.maxjeune-tgvinoui.sncf/api/public/refdata/freeplaces-stations"
    
    params = {"label": label} if label else {}
    headers = get_sncf_headers()
    cookies = get_sncf_cookies()
    
    try:
        response = requests.get(url, params=params, headers=headers, cookies=cookies, timeout=10)
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {
                "success": False, 
                "error": f"API SNCF erreur {response.status_code}", 
                "details": response.text[:200]
            }
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Timeout: L'API SNCF ne répond pas"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Erreur de connexion à l'API SNCF"}
    except Exception as e:
        return {"success": False, "error": f"Erreur inattendue: {str(e)}"}

def filter_trains_by_time(proposals: List[Dict], time_start: str, time_end: str) -> List[Dict]:
    filtered = []
    for proposal in proposals:
        dep_time = proposal.get('dep', '')[:5]
        if time_start <= dep_time <= time_end:
            filtered.append(proposal)
    return filtered
