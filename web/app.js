"use strict";
// The page: checks the player's ROM (PRG0 or PRG1), runs the build in a worker, offers the game and the patch.
// (Adapted from the Zelda 1 Gambitomizer's page.)

const KNOWN = {   // SHA-1 of the ROM without its 16-byte header
  "a12d74c73a0481599a5d832361d168f4737bbcf6": "PRG0",
  "be2f5dc8c5ba8ec1a344a71f9fb204750af24fe7": "PRG1",
};
// custom graphics: a ROM whose only changes are in the sprite and background pattern blocks, Link's colors and the
// look-only data (z1rpg.rom: SPRITE_BLOCKS, BG_BLOCKS, LINK_COLOR_BYTES, LOOK_BYTES; offsets here without the
// header) is taken: with those bytes zeroed it is clean PRG0 or PRG1
const GFX_BYTES = [[32895, 1792], [53595, 1824], [55419, 544], [55963, 544], [56507, 256], [56763, 544], [57307, 1024],
  [58331, 1024], [59355, 1024], [34687, 1792], [49435, 2080], [51515, 2080], [19892, 2304], [22196, 2064],
  [41607, 3], [27541, 3], [103188, 3], [103440, 3], [103692, 3], [103944, 3], [104196, 3], [104448, 3], [104700, 3],
  [104952, 3], [105204, 3], [105456, 3], [38243, 3], [105708, 3], [105712, 3], [105716, 3],
  [36479, 224], [90094, 240], [43353, 38]];
const MASKED = { "02fd3de86a0d37981ef535b05d01a27dd50ed575": "PRG0", "f008141f40563355bd33963222d93b35560e0cab": "PRG1" };
// Link's tunic colors (the Player tab), "" = the ROM's own
const TUNIC_CHOICES = [["", "From your ROM"], ["29", "Green"], ["1A", "Dark green"], ["2A", "Lime"], ["2C", "Teal"],
  ["21", "Sky blue"], ["32", "Light blue"], ["12", "Blue"], ["02", "Navy"], ["13", "Purple"], ["24", "Violet"],
  ["25", "Pink"], ["14", "Magenta"], ["16", "Red"], ["06", "Dark red"], ["27", "Orange"], ["17", "Brown"],
  ["28", "Gold"], ["38", "Yellow"], ["30", "White"], ["10", "Grey"], ["00", "Dark grey"], ["0F", "Black"]];
const NES_PALETTE = [
  "#545454", "#001e74", "#081090", "#300088", "#440064", "#5c0030", "#540400", "#3c1800",
  "#202a00", "#083a00", "#004000", "#003c00", "#00323c", "#000000", "#000000", "#000000",
  "#989698", "#084cc4", "#3032ec", "#5c1ee4", "#8814b0", "#a01464", "#982220", "#783c00",
  "#545a00", "#287200", "#087c00", "#007628", "#006678", "#000000", "#000000", "#000000",
  "#eceeec", "#4c9aec", "#787cec", "#b062ec", "#e454ec", "#ec58b4", "#ec6a64", "#d48820",
  "#a0aa00", "#74c400", "#4cd020", "#38cc6c", "#38b4cc", "#3c3c3c", "#000000", "#000000",
  "#eceeec", "#a8ccec", "#bcbcec", "#d4b2ec", "#ecaeec", "#ecaed4", "#ecb4b0", "#e4c490",
  "#ccd278", "#b4de78", "#a8e290", "#98e2b4", "#a0d6e4", "#a0a2a0", "#000000", "#000000"];
const $ = (id) => document.getElementById(id);
let rom = null, ready = false, version = "";
const worker = new Worker("worker.js");

function status(text, bad = false) { $("status").textContent = text; $("status").className = bad ? "bad" : ""; }
function refresh() { $("build").disabled = !(ready && rom); }

async function sha1(bytes) {
  const d = await crypto.subtle.digest("SHA-1", bytes);
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// (owner 2026-12-30) a rejected ROM: which 16-byte spots differ from the closest clean ROM, outside the allowed bytes.
// romdiff.json (tools/make_romdiff.py) holds a 16-bit hash of each piece of each clean ROM, never the game itself.
async function romDiff(bytes) {
  let t;
  try { t = await (await fetch("romdiff.json", { cache: "no-cache" })).json(); } catch (e) { return "Couldn't load the spot list."; }
  const m = bytes.slice(16);
  for (const [o, n] of GFX_BYTES) m.fill(0, o, o + n);
  const C = t.chunk, mine = [];
  for (let i = 0; i < m.length; i += C) {
    let h = 0x811C9DC5;
    for (let j = i; j < i + C; j++) h = Math.imul(h ^ m[j], 0x01000193) >>> 0;
    mine.push(h & 0xFFFF);
  }
  let best = null;
  for (const v of ["PRG0", "PRG1"]) {
    const raw = atob(t[v]), diff = [];
    for (let k = 0; k < mine.length; k++)
      if ((raw.charCodeAt(2 * k) | raw.charCodeAt(2 * k + 1) << 8) !== mine[k]) diff.push(k);
    if (!best || diff.length < best.diff.length) best = { v, diff };
  }
  const runs = [];   // neighbouring pieces as one spot
  for (const k of best.diff) {
    const r = runs[runs.length - 1];
    if (r && r[1] === k - 1) r[1] = k; else runs.push([k, k]);
  }
  const hex = (n, w) => n.toString(16).toUpperCase().padStart(w, "0");
  const spot = ([a, b]) => {
    const lo = a * C, hi = b * C + C - 1, bank = lo >> 14, cpu = (bank === 7 ? 0xC000 : 0x8000) + (lo & 0x3FFF);
    return `bank ${bank} $${hex(cpu, 4)}-$${hex(cpu + hi - lo, 4)} (file $${hex(lo + 16, 5)}-$${hex(hi + 16, 5)})`;
  };
  const shown = runs.slice(0, 12).map(spot).join("; ");
  if (!runs.length) return `Closest to ${best.v}, but the changed spot couldn't be pinned down.`;
  return `Closest to ${best.v}. Changed outside what's allowed (somewhere in each of these ${C}-byte stretches): ` +
    `${shown}${runs.length > 12 ? `; and ${runs.length - 12} more` : ""}.`;
}

$("rom").addEventListener("change", async (ev) => {
  rom = null; refresh();
  const f = ev.target.files[0];
  if (!f) return;
  let bytes = new Uint8Array(await f.arrayBuffer());
  // the header's own bytes never matter: a ROM without one, or with an odd one, gets the game's
  const HEADER = [0x4E, 0x45, 0x53, 0x1A, 0x08, 0x00, 0x12, 0x00, 0, 0, 0, 0, 0, 0, 0, 0];
  if (bytes.length === 131072) { const b = new Uint8Array(131088); b.set(bytes, 16); bytes = b; }
  if (bytes.length === 131088) bytes.set(HEADER, 0);
  let which = bytes.length === 131088 ? KNOWN[await sha1(bytes.subarray(16))] : null, custom = false;
  if (!which && bytes.length === 131088) {
    const m = bytes.slice(16);
    for (const [o, n] of GFX_BYTES) m.fill(0, o, o + n);
    which = MASKED[await sha1(m)];
    custom = !!which;
  }
  if (!which) {
    $("rominfo").textContent = "Not a clean Legend of Zelda (USA) ROM, PRG0 or PRG1. Custom graphics and Link's " +
      "colors are fine, but only the sprites, the background and title tiles, the dungeon door faces and Link's " +
      "colors may be changed.";
    $("rominfo").className = "bad";
    status(bytes.length === 131088 ? await romDiff(bytes) :
      `The file is ${f.size} bytes; the game is 131,088 (or 131,072 without its header).`, true);
    return;
  }
  status("");
  rom = bytes;
  TUNICS.forEach(swatch);
  $("rominfo").textContent = `${which}${custom ? " with custom graphics or colors" : ""}: OK`;
  $("rominfo").className = "good";
  refresh();
});

function download(bytes, name) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([bytes], { type: "application/octet-stream" }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}

// each option's tip on a "?" beside its name (hover, or tap / Tab to it)
document.querySelectorAll("label[data-tip]").forEach((l) => {
  const q = Object.assign(document.createElement("span"), { className: "qm", textContent: "?", tabIndex: 0 });
  q.dataset.tip = l.dataset.tip;
  q.setAttribute("aria-label", l.dataset.tip);
  q.addEventListener("click", (ev) => ev.preventDefault());     // (not the label's control)
  delete l.dataset.tip;
  const span = l.querySelector(":scope > span");
  const text = span ? span.firstChild : [...l.childNodes].find((n) => n.nodeType === 3 && n.textContent.trim());
  if (!text) return;
  const words = text.textContent.trim().split(" ");
  const last = Object.assign(document.createElement("span"), { textContent: words.pop() });
  last.style.whiteSpace = "nowrap";               // (the "?" stays with the name's last word)
  last.append(q);
  const parts = [...(words.length ? [words.join(" ") + " "] : []), last];
  if (span) text.replaceWith(...parts);
  else {
    const name = document.createElement("span");
    name.append(...parts);
    text.replaceWith(name);
  }
});

// the tabs
document.querySelectorAll(".tab").forEach((t) => t.addEventListener("click", () => {
  document.querySelectorAll(".tab").forEach((u) => {
    u.setAttribute("aria-selected", String(u === t));
    $(u.dataset.panel).hidden = u !== t;
  });
}));

// the randomizer's options, remembered in this browser
const OPTIONS_KEY = "z1rpg-options-test";
const optionBoxes = [...document.querySelectorAll("[data-option]")];
try {
  const saved = JSON.parse(localStorage.getItem(OPTIONS_KEY) || "{}");
  optionBoxes.forEach((s) => { if ([...s.options].some((o) => o.value === saved[s.id])) s.value = saved[s.id]; });
} catch (e) { /* no storage: the defaults */ }
// (0.143, owner 2026-12-17) the dungeon's two boxes - Dungeon (1Q / random shapes / mixed chaos) and Dungeon room
// shuffle (off / within / across: 1Q dungeons only; the shapes always across) - kept in the hidden "dungeons" box,
// the one the build, the flagset and the browser's memory read
// (owner 2026-12-18) 2Q dungeons: the hidden "secondq" box on; the dungeons box its rooms' shuffle (off, within, full)
const fromDungeons = () => {
  const v = $("dungeons").value, shaped = ["shapes", "mixed"].includes(v);
  const q2 = ["off", "within", "full"].includes(v) && $("secondq").value === "yes";
  $("dshape").value = shaped ? v : (q2 ? "2q" : "1q");
  $("drooms").value = shaped ? "full" : v;
  $("drooms").disabled = shaped;                    // (0.167: 2Q dungeons' rooms shuffle too)
  const q2l = ["2q", "2qchaos"].includes($("dlogic").value) || (["default", "tchaos"].includes($("dlogic").value) && q2);
  $("pushq").disabled = q2l;
  if (q2l) $("pushq").value = "no";                 // (2Q push blocks can't go with 2Q dungeons or 2Q logic)
  if (shaped && $("secondq").value === "yes") $("secondq").value = "no";   // (2Q dungeons: not with shapes)
};
const toDungeons = () => {
  const s = $("dshape").value, q2 = s === "2q" ? "yes" : "no";
  const v = ["1q", "2q"].includes(s) ? $("drooms").value : s;
  const ch = [["secondq", q2], ["dungeons", v]].filter(([id, x]) => $(id).value !== x);
  ch.forEach(([id, x]) => { $(id).value = x; });    // (both first, then their events: each sees the other's new value)
  ch.forEach(([id]) => $(id).dispatchEvent(new Event("change")));
  fromDungeons();
};
$("dshape").addEventListener("change", () => {
  if (["1q", "2q"].includes($("dshape").value) && $("drooms").disabled) $("drooms").value = "off";
  toDungeons();
});
$("drooms").addEventListener("change", toDungeons);
$("dungeons").addEventListener("change", fromDungeons);
$("secondq").addEventListener("change", fromDungeons);
$("dlogic").addEventListener("change", fromDungeons);
fromDungeons();
// extra dungeon entrances: random shapes only
const extraOk = () => {
  $("extra").disabled = !["shapes", "mixed"].includes($("dungeons").value);
  $("anyroads").disabled = !["all", "open18", "random"].includes($("owshuffle").value);   // (with the caves shuffled)
  // (the test site) gambitomize: RPG on or off, any overworld, 1Q levels (shuffled any way, with 1Q logic) for now
  // (the test site: gambitomize goes with every overworld, dungeon type and logic)
  for (const id of ["extra", "anyroads"])           // (0.170, owner 2026-12-19: an option that can't go with the
    if ($(id).disabled && $(id).selectedIndex) {    //  others is off - in the box and in the flags)
      $(id).selectedIndex = 0;
      $(id).dispatchEvent(new Event("change"));
    }
};
$("dungeons").addEventListener("change", extraOk);
$("owshuffle").addEventListener("change", extraOk);
for (const id of ["secondq", "dlogic", "rpg"]) $(id).addEventListener("change", extraOk);
extraOk();
optionBoxes.forEach((s) => s.addEventListener("change", () => {
  try { localStorage.setItem(OPTIONS_KEY, JSON.stringify(Object.fromEntries(optionBoxes.map((b) => [b.id, b.value])))); }
  catch (e) { /* not remembered */ }
}));

// (owner 2026-12-15) the flagset: the options as one alphanumeric code (z1rpg.build's flagset: each option's place in
// its values, the first option the lowest digit of a mixed-radix number, base 36, at least 3 digits)
const FLAGS = ["armos", "anyroads", "extra", "majors", "mapcomp", "hearts", "dungeons", "pushq", "enemies",
  "bosses", "ganonzelda", "chaos", "secondq", "dlogic", "bombmen", "goriya", "rpg", "start", "owquest", "owshuffle", "counter", "levelnum", "spoiler", "gambit", "newenemies", "shrines", "relics", "droptiles", "markers"];   // (0.140: the HUD flags last - old codes keep
                                                                       //  their meaning; 0.165: 2Q dungeons after them)
// (owner 2026-12-16) "chaos": mixed chaos - the dungeon rooms' last choice, coded as random shapes with this last flag
// set (codes from before it keep their meaning). [radix, index] of each flag:
function flagPick(id) {
  if (id === "chaos") return [2, $("dungeons").value === "mixed" ? 1 : 0];
  // (0.170, owner 2026-12-19) an option that can't go with the others counts as off in the flags
  if (id === "secondq" && !["off", "within", "full"].includes($("dungeons").value)) return [2, 0];
  if (id !== "dungeons" && $(id).disabled) return [$(id).options.length, 0];
  if (id === "dungeons") return [4, Math.min($("dungeons").selectedIndex, 3)];
  return [$(id).options.length, $(id).selectedIndex];
}
let builtFlags = "";
function flagCode() {
  let n = 0;
  for (const id of [...FLAGS].reverse()) { const [k, i] = flagPick(id); n = n * k + i; }
  return n.toString(36).toUpperCase().padStart(3, "0");
}
function setFlags(code) {
  if (!/^[0-9A-Za-z]{1,12}$/.test(code)) return false;
  let n = parseInt(code, 36);
  const picks = [];
  for (const id of FLAGS) { const k = flagPick(id)[0]; picks.push(n % k); n = Math.floor(n / k); }
  if (n) return false;
  FLAGS.forEach((id, i) => { if (id !== "chaos") $(id).selectedIndex = picks[i]; });
  if (picks[FLAGS.indexOf("chaos")] && $("dungeons").value === "shapes") $("dungeons").value = "mixed";
  typing = true;                                    // (the box keeps what is being typed)
  try {
    FLAGS.forEach((id) => { if (id !== "chaos") $(id).dispatchEvent(new Event("change")); });
  } finally {
    typing = false;                                 // (0.171: never left on - the code would stop following the boxes)
  }
  return true;
}
let typing = false;
// (owner 2026-12-20) presets: a preset fills in the flags; any option changed (the code no longer a preset's) - Custom
const presetOf = (code) => [...$("preset").options].find((o) => o.value && o.value === code);
const showPreset = (code) => { const o = presetOf(code); $("preset").value = o ? o.value : ""; };
const showFlags = () => {
  if (typing) return;
  const code = flagCode();
  $("flags").value = code; $("flags").classList.remove("bad");
  showPreset(code);
};
FLAGS.forEach((id) => { if (id !== "chaos") $(id).addEventListener("change", showFlags); });
$("flags").addEventListener("input", () => {
  const v = $("flags").value.trim();
  const ok = setFlags(v);
  $("flags").classList.toggle("bad", !ok && v !== "");
  showPreset(ok ? flagCode() : "");
});
$("preset").addEventListener("change", () => {
  const code = $("preset").value;
  if (!code) return;                                // (Custom: the options as they are)
  setFlags(code);
  showFlags();
});
// (0.171, owner 2026-12-19: a code left showing what the boxes no longer said) typed in and left: the boxes' own code
$("flags").addEventListener("change", showFlags);
$("dshape").addEventListener("change", showFlags);
$("drooms").addEventListener("change", showFlags);
$("flags").addEventListener("change", showFlags);    // (leaving the box: the code as it is now)
$("copy-flags").addEventListener("click", async () => {
  showFlags();
  try { await navigator.clipboard.writeText($("flags").value); $("copy-flags").textContent = "Copied"; }
  catch (e) { $("flags").select(); $("copy-flags").textContent = "Ctrl+C"; }
  setTimeout(() => { $("copy-flags").textContent = "Copy"; }, 1500);
});
showFlags();

// the player's options, remembered in this browser
const PLAYER_KEY = "z1rpg-player-test";
const playerBoxes = [...document.querySelectorAll("[data-player]")];
try {
  const saved = JSON.parse(localStorage.getItem(PLAYER_KEY) || "[]");
  playerBoxes.forEach((b) => { b.checked = saved.includes(b.dataset.player); });
} catch (e) { /* no storage: the defaults */ }
// Link's tunic: three pickers (no ring, blue ring, red ring); with any picked the build gets all three
// ("tunic=AA,BB,CC", the unpicked ones as the ROM has them)
const TUNICS = ["tunic0", "tunic1", "tunic2"];
const romTunic = () => (rom ? [...rom.slice(41623, 41626)] : [0x29, 0x32, 0x16]);
function tunicSetting() {
  const picks = TUNICS.map((id) => $(id).value);
  if (picks.every((v) => !v)) return null;
  const own = romTunic();
  return "tunic=" + picks.map((v, k) => v || own[k].toString(16).padStart(2, "0")).join(",");
}
function swatch(id) {
  const v = $(id).value, c = v ? parseInt(v, 16) : romTunic()[Number(id.slice(-1))];
  $(id + "-sw").style.background = NES_PALETTE[c & 0x3F];
}
// (owner 2026-12-20) the level word: the word over the dungeon map in place of LEVEL (z1rpg.player's levelword)
const LEVEL_WORDS = ["BOARD", "ASYLUM", "PRISON", "CACTUS", "ARENA", "RINK", "SEWER", "WORLD", "SECTOR", "SHRINE",
  "CAVERN", "GROTTO", "RUIN", "CRYPT", "MAZE", "ZONE", "AREA", "GAOL", "CASTLE", "PALACE"];
const LVWORD_KEY = "z1rpg-levelword-test";
function levelWord() {
  const m = $("lvword-mode").value;
  if (m === "random") return LEVEL_WORDS[Math.floor(Math.random() * LEVEL_WORDS.length)];
  const w = $("lvword").value.trim().toUpperCase();
  return m === "custom" && /^[A-Z]{4,6}$/.test(w) ? w : null;
}
function lvwordShow() {
  $("lvword").hidden = $("lvword-mode").value !== "custom";
  const w = $("lvword").value.trim();
  $("lvword").classList.toggle("bad", $("lvword-mode").value === "custom" && !/^[A-Za-z]{4,6}$/.test(w));
  try { localStorage.setItem(LVWORD_KEY, JSON.stringify([$("lvword-mode").value, w])); } catch (e) { /* not remembered */ }
}
try {
  const [m, w] = JSON.parse(localStorage.getItem(LVWORD_KEY) || '["level", ""]');
  $("lvword-mode").value = ["level", "custom", "random"].includes(m) ? m : "level";
  $("lvword").value = w || "";
} catch (e) { /* the default */ }
$("lvword-mode").addEventListener("change", lvwordShow);
$("lvword").addEventListener("input", () => { $("lvword").value = $("lvword").value.replace(/[^A-Za-z]/g, ""); lvwordShow(); });
lvwordShow();
const player = () => {
  const out = playerBoxes.filter((b) => b.checked).map((b) => b.dataset.player);
  const t = tunicSetting();
  const w = levelWord();
  return [...out, ...(t ? [t] : []), ...(w ? ["levelword=" + w] : [])];
};
const playerSave = () => {
  try {
    localStorage.setItem(PLAYER_KEY, JSON.stringify([...playerBoxes.filter((b) => b.checked).map((b) => b.dataset.player),
      ...TUNICS.map((id) => `${id}:${$(id).value}`)]));
  } catch (e) { /* not remembered */ }
};
for (const id of TUNICS) {
  for (const [v, name] of TUNIC_CHOICES) $(id).append(Object.assign(document.createElement("option"), { value: v, textContent: name }));
  try {
    const saved = JSON.parse(localStorage.getItem(PLAYER_KEY) || "[]").find((x) => x.startsWith(id + ":"));
    if (saved && TUNIC_CHOICES.some(([v]) => v === saved.slice(id.length + 1))) $(id).value = saved.slice(id.length + 1);
  } catch (e) { /* the default */ }
  $(id).addEventListener("change", () => { swatch(id); playerSave(); });
  swatch(id);
}
playerBoxes.forEach((b) => b.addEventListener("change", playerSave));

// the seed: a whole number (the build's); Random and Copy buttons
const newSeed = () => String(Math.floor(Math.random() * 2 ** 31));
$("seed").addEventListener("input", () => { $("seed").classList.toggle("bad", !/^\d*$/.test($("seed").value.trim())); });
$("random-seed").addEventListener("click", () => { $("seed").value = newSeed(); $("seed").classList.remove("bad"); });
$("copy-seed").addEventListener("click", async () => {
  if (!$("seed").value.trim()) $("seed").value = newSeed();
  try { await navigator.clipboard.writeText($("seed").value.trim()); $("copy-seed").textContent = "Copied"; }
  catch (e) { $("seed").select(); $("copy-seed").textContent = "Ctrl+C"; }
  setTimeout(() => { $("copy-seed").textContent = "Copy"; }, 1500);
});

let last = null;
$("build").addEventListener("click", () => {
  if (!rom) return;
  let seed = $("seed").value.trim();
  if (!/^\d*$/.test(seed)) { status("The seed is a whole number (or blank for a random one).", true); return; }
  if (!seed) { seed = newSeed(); $("seed").value = seed; }
  $("build").disabled = true;
  $("result").hidden = true;
  status("Building...");
  builtFlags = flagCode();                          // (owner 2026-12-23: the file name - version, flagset, seed)
  worker.postMessage({ type: "build", rom: rom.slice().buffer, seed: Number(seed),
                       overworld: "no", majors: $("majors").value, mapcomp: $("mapcomp").value,
                       hearts: $("hearts").value, dungeons: $("dungeons").value, pushq: $("pushq").value, secondq: $("secondq").value, dlogic: $("dlogic").value, bombmen: $("bombmen").value, goriya: $("goriya").value, rpg: $("rpg").value, start: $("start").value, owquest: $("owquest").value, owshuffle: $("owshuffle").value, counter: $("counter").value, levelnum: $("levelnum").value, extra: $("extra").value, armos: $("armos").value, anyroads: $("anyroads").value, enemies: $("enemies").value, bosses: $("bosses").value, ganonzelda: $("ganonzelda").value, spoiler: $("spoiler").value, gambit: $("gambit").value, newenemies: $("newenemies").value, shrines: $("shrines").value, relics: $("relics").value, droptiles: $("droptiles").value, markers: $("markers").value, player: player() });
});

worker.onmessage = (ev) => {
  const m = ev.data;
  if (m.type === "status") status(m.text);
  else if (m.type === "ready") {
    ready = true; version = m.version;
    $("version").textContent = `Version ${version}`;
    status(rom ? "" : "Choose your ROM to start.");
    refresh();
  } else if (m.type === "error") { status(m.text, true); refresh(); }
  else if (m.type === "result") {
    const seed = $("seed").value.trim();
    const base = `Z1RPG-${version}-${builtFlags}-${seed}`;
    last = { rom: m.rom, ips: m.ips, base, spoiler: m.spoiler || "" };
    $("get-spoiler").hidden = !last.spoiler;
    $("log").textContent = m.log;
    // (owner 2026-12-21) the file code: the four pictures the game shows above the first file
    const fc = $("filecode"); fc.textContent = "";
    for (const [name, pic] of (m.icons || [])) {
      const cell = document.createElement("figure"), img = document.createElement("img"), cap = document.createElement("figcaption");
      img.src = pic; img.alt = name; cap.textContent = name;
      cell.append(img, cap); fc.appendChild(cell);
    }
    $("result").hidden = false;
    status("Done.");
    refresh();
  }
};
$("get-rom").addEventListener("click", () => last && download(last.rom, last.base + ".nes"));
$("get-ips").addEventListener("click", () => last && download(last.ips, last.base + ".ips"));
$("get-spoiler").addEventListener("click", () => last && last.spoiler &&
  download(new TextEncoder().encode(last.spoiler), last.base + "-spoiler.txt"));

// (owner 2026-12-20) RPG off: the dungeon logic's "same as dungeons" is Classic (ZORA's room items: z1rpg.dshuffle's classic)
function dlogicLabel() {
  const o = document.querySelector('#dlogic option[value="default"]');
  const r = $("rpg").value;
  o.textContent = r === "off" ? "Classic" : r === "random" ? "Same as dungeons (Classic if RPG rolls off)" : "Same as dungeons";
}
$("rpg").addEventListener("change", dlogicLabel);
dlogicLabel();


