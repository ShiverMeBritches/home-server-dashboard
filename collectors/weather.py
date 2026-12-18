# collectors/weather.py: Phase 4
#
# TODO
#   CACHE = {data: None, fetched_at: None}
#
#   function get_weather(settings):
#       if cache has data and it is younger than cache_minutes: return it
#       try:
#           GET https://api.open-meteo.com/v1/forecast with lat, lon, current=..., daily=..., timezone=auto
#           reshape: current conditions + zip the daily lists into one object per day
#           add a label/icon for each weather_code (WMO table)
#           store in cache with fetched_at = now
#       except network/API error:
#           log it, return the stale cached data (or an "unavailable" marker)
#       return cached data
