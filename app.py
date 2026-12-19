import yaml
from fastapi import FastAPI

from collectors.services import check_one
from collectors.system import collect_system

with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)
app = FastAPI()


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/system")
def get_system_info():
    return collect_system()


@app.get("/api/services")
def get_services_status():
    for x in config["services"]:
        service_list = []
        service_list.append(check_one(x))
        return service_list


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=config["server"]["host"], port=config["server"]["port"])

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
