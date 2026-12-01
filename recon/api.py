from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from recon.harness import PROJECT_ROOT
from recon.history import list_checks


app = FastAPI(title="Recon review API")


@app.get("/api/checks")
def get_checks() -> list[dict]:
    return list_checks()


frontend = PROJECT_ROOT / "frontend" / "dist"
if frontend.is_dir():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
