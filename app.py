import yaml
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from collectors.services import check_all
from collectors.system import collect_system
from collectors.weather import check_weather

with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def get_index():
    return FileResponse("templates/index.html")


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/system")
def get_system_info():
    # config.get returns None if there's no "disks" section, so this is optional
    return collect_system(config.get("disks"))


@app.get("/api/services")
def get_services_status():
    return check_all(config["services"])


@app.get("/api/weather")
def get_weather():
    return check_weather(config["weather"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=config["server"]["host"], port=config["server"]["port"])

# TODO Phase 5
#   route GET /             -> render templates/index.html
#   serve /static           -> static/ folder
#
# TODO Phase 7
#   route GET /api/media    -> return get_media(config["media"])
