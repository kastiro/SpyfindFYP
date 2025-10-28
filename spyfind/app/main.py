"""FastAPI application entry point."""
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.database import init_db
from app.routes import router

# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title="Spyfind",
    description="Twitter/X simulation for bot detection testing",
    version="1.0.0"
)

# Include API routes
app.include_router(router)

# Mount static files (frontend)
static_dir = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def read_root():
    """Serve the main frontend."""
    html_path = os.path.join(static_dir, "index.html")
    if os.path.exists(html_path):
        return FileResponse(html_path, media_type="text/html")
    return {"message": "Spyfind API - Visit /docs for API documentation"}


@app.get("/docs", include_in_schema=False)
def get_docs():
    """Redirect to OpenAPI docs."""
    return FileResponse(path="/docs")


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
