"""CurseForge metadata queries. No mod downloads or local profile operations."""
from collections import OrderedDict
import json
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://api.curseforge.com/v1"
LOADERS = {"forge": 1, "fabric": 4, "quilt": 5, "neoforge": 6}


class CatalogUnavailable(RuntimeError):
    pass


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, url):
        return None


class CurseForgeCatalog:
    def __init__(self, api_key, *, opener=None):
        if not isinstance(api_key, str) or not api_key.strip():
            raise ValueError("An approved CurseForge API key is required.")
        self._key = api_key.strip()
        self._opener = opener or build_opener(_NoRedirect())
        self._cache = OrderedDict()

    def _get(self, endpoint, parameters=None):
        url = API + endpoint + ("?" + urlencode(parameters) if parameters else "")
        cached = self._cache.get(url)
        if cached and time.monotonic() - cached[0] < 120:
            return json.loads(cached[1])["data"]
        request = Request(url, headers={"x-api-key": self._key, "Accept": "application/json",
            "User-Agent": "FlairyIA-Minecraft-Tools/0.1"})
        try:
            with self._opener.open(request, timeout=20) as response:
                raw = response.read(2_000_001)
        except HTTPError as error:
            raise CatalogUnavailable(f"CurseForge API returned HTTP {error.code}.") from None
        if len(raw) > 2_000_000:
            raise CatalogUnavailable("Catalog response exceeded the size limit.")
        body = json.loads(raw)
        if not isinstance(body, dict) or "data" not in body:
            raise CatalogUnavailable("Invalid catalog response.")
        self._cache[url] = (time.monotonic(), raw)
        while len(self._cache) > 32:
            self._cache.popitem(last=False)
        return body["data"]

    def search(self, query, *, minecraft_version, loader, limit=10):
        if not isinstance(query, str) or not query.strip() or len(query) > 160:
            raise ValueError("Provide a query of 1 to 160 characters.")
        if not isinstance(minecraft_version, str) or not re.fullmatch(r"(?:1\.\d{1,2}(?:\.\d{1,2})?|\d{2}\.\d{1,2}(?:\.\d{1,2})?)", minecraft_version):
            raise ValueError("Provide an exact Minecraft Java version.")
        if loader not in LOADERS or type(limit) is not int or not 1 <= limit <= 20:
            raise ValueError("Unsupported loader or page size.")
        return self._get("/mods/search", {"gameId": 432, "classId": 6,
            "searchFilter": query.strip(), "gameVersion": minecraft_version,
            "modLoaderType": LOADERS[loader], "pageSize": limit, "sortField": 6, "sortOrder": "desc"})

    def file(self, project_id, file_id):
        if any(type(value) is not int or value <= 0 for value in (project_id, file_id)):
            raise ValueError("Use positive project and file identifiers.")
        return self._get(f"/mods/{project_id}/files/{file_id}")
