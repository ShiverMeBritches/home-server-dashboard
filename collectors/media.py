# collectors/media.py: Phase 7 (media card: Radarr, Sonarr, Plex)
#
# Same pattern as weather.py: httpx.get -> .json() -> reshape -> cache.
# The new part is the API key, sent as a header on every request.
#
# Setup (once):
#   Radarr / Sonarr: Settings -> General -> API Key
#   Plex token: support.plex.tv, search "Finding an authentication token"
#   Put all three in config.yaml under media: (see config.example.yaml).
#   config.yaml is git-ignored, so the keys never reach GitHub.
#
# ---------------------------------------------------------------------------
# Step 1: talk to Radarr
#   function arr_get(settings, path):
#       GET settings.url + path with headers {"X-Api-Key": settings.api_key}, timeout
#       raise_for_status, return .json()
#   Try it: arr_get(radarr, "/api/v3/system/status") -> should show its version
#
# Step 2: library counts
#   radarr: GET /api/v3/movie   -> a list of movies
#       total      = how many movies
#       downloaded = how many have hasFile == true
#   sonarr: GET /api/v3/series  -> a list of shows
#       total = how many shows; episodes = add up each show's statistics.episodeFileCount
#
# Step 3: recently downloaded
#   GET /api/v3/history?pageSize=10&sortKey=date&sortDirection=descending
#       the list is under "records"
#       keep only eventType == "downloadFolderImported" (actually landed in the library)
#       for each: title + date (tip: add &includeMovie=true / &includeSeries=true&includeEpisode=true
#       so the record carries the movie or show name)
#
# Step 4: downloading now
#   GET /api/v3/queue -> "records": title, size, sizeleft
#       progress % = (size - sizeleft) / size * 100   (watch out for size == 0)
#
# Step 5: Plex, what's playing and last watched
#   headers {"X-Plex-Token": token, "Accept": "application/json"}  (Plex sends XML without Accept)
#   GET {plex_url}/status/sessions               -> who is streaming right now
#   GET {plex_url}/status/sessions/history/all?sort=viewedAt:desc
#                                                -> watch history, newest first
#   Everything is inside ["MediaContainer"]; open it in a browser first and look around
#
# Step 6: put it together
#   function get_media(settings):
#       cache like weather.py (these lists can be big; 5 minutes is plenty)
#       each source in its own try/except: if Sonarr is down, still show Radarr
#       return {radarr: {...}, sonarr: {...}, plex: {...}, recent: [...], queue: [...]}
#
# Done when: the Media card shows your library counts, the last few downloads,
#            and what's playing in Plex, and stopping Sonarr hides only Sonarr's part.
