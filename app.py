import yaml
from fastapi import FastAPI

from collectors.system import collect_system

with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)
app = FastAPI()


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/system")
async def get_system_info():
    return collect_system()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=config["server"]["host"], port=config["server"]["port"])
# app.py: the web app (Phase 1, then grows each phase)
#
# TODO Phase 1
#   load settings from config.yaml
#   create the app (FastAPI or Flask)
#   route GET /api/health -> {"status": "ok"}
#   run on settings.server.host : settings.server.port
#
# TODO Phase 2
#   route GET /api/system   -> return collect_system()
#
# TODO Phase 3
#   route GET /api/services -> return check_all(settings.services)
#
# TODO Phase 4  
#   route GET /api/weather  -> return get_weather(settings.weather)
#
# TODO Phase 5
#   route GET /             -> render templates/index.html
#   serve /static           -> static/ folder
