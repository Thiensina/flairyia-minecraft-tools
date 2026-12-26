# FlairyIA Minecraft Tools

Public documentation and a small catalog client for the Minecraft Java integration of FlairyIA, a local personal assistant under development.

## Scope

- Research CurseForge projects, versions, loaders and file metadata.
- Help plan modpacks using original project links and manifests.
- Keep development projects separate from installed profiles and worlds.
- Develop Paper plugins and resource packs in local workspaces.

CurseForge API access is being requested. Live catalog queries and mod dependency resolution have not been validated without an approved API key. This repository does not include a key, a mod archive, a modpack profile or the private desktop application.

## Catalog client

`catalog.py` contains the public catalog client implementation. It requires Python 3.11 or newer and uses only the standard library. An approved API key must be provided by the caller at runtime. The client supports metadata queries only and does not download or redistribute mod files.

```python
import os
from catalog import CurseForgeCatalog

client = CurseForgeCatalog(os.environ["CURSEFORGE_API_KEY"])
projects = client.search("exploration", minecraft_version="1.20.1", loader="forge")
```

Run the local unit tests with `python -m unittest discover -s tests`.
Unit tests validate request construction and local checks. They do not prove live API access or compatibility of a collection of mods.

## Author permissions

The integration keeps original credits and project links. File availability and redistribution depend on each author's permissions. A modpack manifest references original project and file identifiers. This project does not re-host third-party mod archives.

## Privacy

This is a separate public component. It contains no personal account details, application configuration, credentials, chat history, local paths, logs, installed profiles or worlds. The presentation page is static, with no account system, forms or analytics scripts.

## References

- [CurseForge API documentation](https://docs.curseforge.com/rest-api/)
- [Paper documentation](https://docs.papermc.io/)

## Status

Personal development project. No monetization model is defined for API access or access to mods. API access and publication of further components remain subject to validation.

