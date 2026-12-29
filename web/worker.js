// The Z1RPG build, run in the browser (Pyodide in a web worker).
// In:  {type: "build", rom: ArrayBuffer (a clean PRG0 or PRG1 ROM), seed: number, overworld, majors ("no" / "yes"),
//       mapcomp, hearts ("no" / "yes" / "inside"), dungeons ("off" / "within" / "full" / "shapes" / "mixed"), pushq ("no" / "yes"), extra ("no" / "yes": random shapes only), armos, anyroads, enemies, bosses ("no" / "yes"), ganonzelda ("no" / "linked" / "unlinked"), compass, mapname ("off" / "on" / "random"), secondq ("no" / "yes": 2Q dungeons, with dungeons "off" / "within" / "full"), dlogic ("default" / "1q" / "2q" / "random" / "1qchaos" / "2qchaos" / "tchaos"), bombmen, goriya ("no" / "yes" / "random"), rpg ("on" / "off" / "random"), start ("vanilla" / "easy" / "full" / "wood" / "anyroad"), owquest ("1q" / "2q" / "1qmix" / "2qmix" / "random"), owshuffle ("none" / "all" / "dungeons" / "open18" / "random"), counter ("off" / "on" / "compass" / "random"), levelnum ("shown" / "hidden" / "map" / "random"), spoiler ("off" / "on"), player: [names]}
// Out: {type: "status", text} while loading; {type: "ready", version}; {type: "result", rom, ips, log, spoiler, icons: the file code's [name, picture]}
//      or {type: "error", text}
"use strict";

const PYODIDE = "0.28.3";
let pyodide = null;

// z1rpg-build.zip (scripts/package_build.py): z1rpg/, gambit/ (the Gambitomizer's overworld walk) and zora/zora
const GLUE = `
import os, sys
os.environ["GAMBIT_PATH"] = "/g"
os.environ["ZORA_PATH"] = "/g/zora"
sys.path.insert(0, "/g")
from z1rpg import VERSION

def _b(x):
    return x.to_bytes() if hasattr(x, "to_bytes") else bytes(x)

def run_build(rom_bytes, seed, overworld, majors, mapcomp, hearts, spoiler, player, dungeons="off", pushq="no",
              extra="no", armos="no", anyroads="no", enemies="no", bosses="no", ganonzelda="no", compass="off",
              mapname="off", secondq="no", dlogic="default", bombmen="no", goriya="no", rpg="on", start="vanilla", owquest="1q", owshuffle="none", counter="off", levelnum="shown", gambit="off", newenemies="no", shrines="no", relics="no", droptiles="no", variety="no"):
    player = list(player.to_py()) if hasattr(player, "to_py") else list(player or [])
    # every build starts from fresh module state - the package too: its attributes would keep the last build's
    # submodules, and "from . import x" would take those while "from .x import y" makes new ones (two states)
    for m in [m for m in sys.modules if m == "z1rpg" or m.startswith(("z1rpg.", "gambit"))]:
        del sys.modules[m]
    from z1rpg import build as B, rom as R, rando
    src = _b(rom_bytes)
    seed = int(seed)
    info = {"want_spoiler": spoiler == "on"}
    options = {"overworld": overworld == "yes", "majors": majors == "yes", "mapcomp": mapcomp, "hearts": hearts,
               "dungeons": dungeons, "pushq": pushq == "yes" and secondq != "yes",
               "secondq": secondq == "yes" and dungeons in ("off", "within", "full"),
               "extra": extra == "yes" and dungeons in ("shapes", "mixed"), "armos": armos == "yes",
               "anyroads": anyroads == "yes" and (overworld == "yes" or owshuffle in ("all", "open18", "random")), "enemies": enemies == "yes",
               "bosses": bosses == "yes", "ganonzelda": ganonzelda,
               "dlogic": dlogic, "bombmen": bombmen, "goriya": goriya, "rpg": rpg, "start": start, "owquest": owquest, "owshuffle": owshuffle, "counter": counter, "levelnum": levelnum, "gambit": gambit, "newenemies": newenemies == "yes", "shrines": shrines == "yes", "relics": relics == "yes", "droptiles": droptiles == "yes", "variety": variety == "yes"}
    out = B.build(src, seed=seed, options=options, info=info, player=player)
    log = (f"Z1RPG {VERSION}: {R.version(src)}, seed {seed}, flags {B.flagset(options)}, overworld {overworld}, major items {majors}, "
           f"maps and compasses {mapcomp}, heart containers {hearts}, dungeon rooms {('2Q dungeons, rooms ' + dungeons) if secondq == 'yes' and dungeons in ('off', 'within', 'full') else dungeons}, dungeon logic {dlogic}, 2Q push blocks {pushq}, bomb upgrade men {bombmen}, hungry Goriya {goriya}, RPG {rpg}, start screen {start}, overworld quest {owquest}, overworld shuffle {owshuffle}, item counter {counter}, level numbers {levelnum}, "
           f"extra dungeon entrances {extra if dungeons in ('shapes', 'mixed') else 'no'}, Armos {armos}, any roads {anyroads}, enemies {enemies}, bosses {bosses}, Ganon and Zelda {ganonzelda}, "
           f"spoiler log {spoiler}, gambitomize {gambit}, new enemies {newenemies}, shrines {shrines}, relics {relics}, drop tiles {droptiles}, enemy variety {variety}, "
           f"player {','.join(player) or '-'}")
    text = info.get("spoiler_text", "")
    # (owner 2026-12-21) the file code: the four pictures above the first file (z1rpg.title)
    icons = [[n, f"img/code/{i:02d}.png"] for n, i in zip(info.get("filecode", []), info.get("filecode_idx", []))]
    log += "\\nFile code: " + ", ".join(n for n, _ in icons)
    return out, R.make_ips(src, out), log, text, icons
`;

async function init() {
  postMessage({ type: "status", text: "Loading Python (the first time takes a little while)..." });
  importScripts(`https://cdn.jsdelivr.net/pyodide/v${PYODIDE}/full/pyodide.js`);
  pyodide = await loadPyodide();
  postMessage({ type: "status", text: "Loading the Z1RPG build..." });
  const zip = await (await fetch("z1rpg-build.zip", { cache: "no-cache" })).arrayBuffer();
  pyodide.unpackArchive(zip, "zip", { extractDir: "/g" });
  pyodide.runPython(GLUE);
  postMessage({ type: "ready", version: pyodide.globals.get("VERSION") });
}

const ready = init().catch((e) => postMessage({ type: "error", text: String(e) }));

onmessage = async (ev) => {
  await ready;
  const msg = ev.data;
  if (msg.type !== "build") return;
  try {
    postMessage({ type: "status", text: "Building your game..." });
    const run = pyodide.globals.get("run_build");
    const res = run(new Uint8Array(msg.rom), msg.seed, msg.overworld || "no", msg.majors || "no", msg.mapcomp || "no",
                    msg.hearts || "no", msg.spoiler || "off", msg.player || [],
                    msg.dungeons || "off", msg.pushq || "no", msg.extra || "no",
                    msg.armos || "no", msg.anyroads || "no", msg.enemies || "no",
                    msg.bosses || "no", msg.ganonzelda || "no", msg.compass || "off", msg.mapname || "off", msg.secondq || "no", msg.dlogic || "default", msg.bombmen || "no", msg.goriya || "no", msg.rpg || "on", msg.start || "vanilla", msg.owquest || "1q", msg.owshuffle || "none", msg.counter || "off", msg.levelnum || "shown", msg.gambit || "off", msg.newenemies || "no", msg.shrines || "no", msg.relics || "no", msg.droptiles || "no", msg.variety || "no");
    const [rom, ips, log, spoiler, icons] = res.toJs();
    res.destroy();
    const romBytes = new Uint8Array(rom), ipsBytes = new Uint8Array(ips);
    postMessage({ type: "result", rom: romBytes, ips: ipsBytes, log, spoiler, icons },
                [romBytes.buffer, ipsBytes.buffer]);
  } catch (e) {
    postMessage({ type: "error", text: String(e) });
  }
};
