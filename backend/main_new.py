from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from database import init_database
from routes.auth_routes import router as auth_router
from routes.search_routes import router as search_router
from routes.monitor_routes import router as monitor_router

load_dotenv()
init_database()

app = FastAPI(title="SNCF Max Jeune Monitor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(search_router)
app.include_router(monitor_router)

@app.get("/")
async def root():
    return {
        "message": "SNCF Max Jeune Monitor API",
        "version": "2.0",
        "endpoints": {
            "auth": "/auth",
            "search": "/api",
            "monitor": "/api/monitor"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
