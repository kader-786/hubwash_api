# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import Login_controller, Role_controller, User_controller
from app.config import API_BASE_PATH, ALLOWED_ORIGINS
from app.db import initialize_connection_pool
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Hubwash API",
    description="Hubwash Laundry Management System API",
    version="1.0.0",
    docs_url=f"{API_BASE_PATH}/docs",
    redoc_url=f"{API_BASE_PATH}/redoc",
    openapi_url=f"{API_BASE_PATH}/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    try:
        initialize_connection_pool(minconn=2, maxconn=10)
        logger.info("Database connection pool initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database connection pool: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutting down")


@app.get("/")
async def root():
    return {
        "name":    "Hubwash API",
        "version": "1.0.0",
        "docs":    f"{API_BASE_PATH}/docs"
    }


@app.get(f"{API_BASE_PATH}/health")
async def health_check():
    return {
        "status":  "healthy",
        "api":     "Hubwash API",
        "version": "1.0.0"
    }


app.include_router(Login_controller.router, prefix=API_BASE_PATH)
app.include_router(Role_controller.router,  prefix=API_BASE_PATH)
app.include_router(User_controller.router,  prefix=API_BASE_PATH)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
