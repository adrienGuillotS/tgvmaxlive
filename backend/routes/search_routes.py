from fastapi import APIRouter, HTTPException
from services.sncf_service import search_trains, search_stations

router = APIRouter(prefix="/api", tags=["search"])

@router.post("/search")
async def search_trains_endpoint(
    origin: str,
    destination: str,
    departure_date: str,
    time_start: str = "00:00",
    time_end: str = "23:59"
):
    result = search_trains(origin, destination, departure_date)
    
    if not result.get('success'):
        raise HTTPException(
            status_code=500,
            detail={
                "message": result.get('error'),
                "details": result.get('details', '')
            }
        )
    
    return result.get('data', [])

@router.get("/stations")
async def get_stations(label: str = ""):
    result = search_stations(label)
    
    if not result.get('success'):
        raise HTTPException(
            status_code=500,
            detail={
                "message": result.get('error'),
                "details": result.get('details', '')
            }
        )
    
    return result.get('data', [])
