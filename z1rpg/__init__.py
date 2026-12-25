"""Z1RPG: The Legend of Zelda rebuilt as an RPG (from the Gambitomizer's tools)."""
VERSION = "0.243T"


def _paths() -> None:
    """(0.104) The Gambitomizer and ZORA on the import path before any module needs them (their places: GAMBIT_PATH
    and ZORA_PATH, or beside this repository - as gambit.dungeons finds ZORA). A "zora" already imported as a bare
    folder (no package: the page's /g/zora when /g came first) is forgotten so the real one loads."""
    import os
    import sys
    here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    g = os.environ.get("GAMBIT_PATH", os.path.join(here, "zelda1gambitomizer"))
    z = os.environ.get("ZORA_PATH", os.path.join(os.path.dirname(g.rstrip("/")), "zora"))
    for p in (g, z):                            # (ZORA first on the path)
        if p not in sys.path:
            sys.path.insert(0, p)
    m = sys.modules.get("zora")
    if m is not None and getattr(m, "__file__", None) is None:
        for k in [k for k in sys.modules if k == "zora" or k.startswith("zora.")]:
            del sys.modules[k]


_paths()
