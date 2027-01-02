"use strict";
const $ = id => document.getElementById(id);
const send = message => window.webkit.messageHandlers.compass.postMessage(JSON.stringify(message));
let view = null, zone = null, turn = 0;
const drawn = {};

// Rebuild a part of the page only when it changed, so focus and scrolling stay put.
function part(id, data, build) {
  const key = JSON.stringify(data);
  if (drawn[id] === key) return;
  drawn[id] = key;
  build();
}
function make(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

// Names with a BG Wiki page become links. The app opens them in the browser, or shows the way when it knows the place, or a map of where a monster appears.
let links = {}, routes = {}, spawns = {}, quests = {}, sellers = new Set(), known = null;
window.setLinks = (list, places, monsters, named = {}, sold = [], longer = []) => {
  links = list;
  sellers = new Set(sold);
  quests = named;
  routes = places;
  spawns = monsters;
  // longer: names that are no link but hold one ("Walnut Door"): matched whole, so the short one is not linked inside.
  const names = [...new Set([...Object.keys(list), ...Object.keys(named), ...longer])].sort((a, b) => b.length - a.length).map(n => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace("\\[S\\]", "(?:\\[S\\]|\\(S\\))"));
  known = new RegExp(`(?<![\\w'])(${names.join("|")})(?!\\w| \\[S\\]| \\(S\\))`, "g");
};
// asQuest: the name means the quest or mission here, so the link can open it in the app.
function anchor(text, address, name = text, asQuest = Object.hasOwn(quests, name) && !quests[name].strict) {
  const a = make("a", text);
  a.href = address;
  const open = asQuest ? quests[name].to.filter(([id]) => id !== view?.id) : [];
  if (open.length) {
    a.dataset.quest = open.map(([id]) => id).join(" ");
    a.title = "Open here or on BG Wiki";
    a.setAttribute("aria-haspopup", "true");
    a.onclick = event => { event.preventDefault(); openMenu(a, name, address, open); };
    return a;
  }
  if (sellers.has(name)) {       // an item a shop sells: straight to the one that is quickest to reach
    a.title = "Route to the nearest seller";
    a.onclick = event => { event.preventDefault(); follow({seller: name}); };
    return a;
  }
  if (Object.hasOwn(spawns, name)) {
    a.title = "Show where it appears";
    a.setAttribute("aria-haspopup", "dialog");
    a.onclick = event => { event.preventDefault(); openSpawns(name, address); };
    return a;
  }
  if (!Object.hasOwn(routes, name)) {
    a.title = "Open on BG Wiki";
    return a;
  }
  a.title = "Route or BG Wiki";
  a.setAttribute("aria-haspopup", "true");
  a.onclick = event => { event.preventDefault(); openMenu(a, name, address); };
  return a;
}
// A click on a link: the app keeps where you were, for "Go back", and the page how far you had scrolled.
const scrolls = () => [document.querySelector("main"), $("quest")];
let scrolled = [], restore = null;
function follow(message) {
  scrolled.push(scrolls().map(box => box.scrollTop));
  send({...message, link: true, ...page && {page: ""}});
  document.querySelector("main").scrollTop = $("todo").scrollTop = 0;
}
$("goback").onclick = () => { restore = scrolled.pop() ?? null; send({back: true}); };
// Map packs don't all draw the grid lines in the same place: the app reads it from each picture, and the
// squares, drawn where the game's own maps have the lines, move with it.
const grids = {};       // "zone-map" to how far; null while asked
function lineUp(svg, zone, number) {
  const key = `${zone}-${number}`;
  if (number != null && grids[key] === undefined) {
    grids[key] = null;
    send({grid: [zone, number]});
  }
  for (const part of svg.querySelectorAll("#box,#spawnboxes,.hover,.squares")) part.setAttribute("transform", `translate(${(grids[key] ?? [0, 0]).join(" ")})`);
}
window.setGrid = (key, shift) => {
  grids[key] = shift;
  if (view) lineUp($("svg"), view.zone, view.map);
  if (hunt) lineUp($("spawnmap"), hunt.zone, hunt.map);
};

// The window with a map: every place where a monster appears, or what the player searched for.
let hunt = null;
function openSpawns(name, address) {
  const places = spawns[name];
  const draw = number => {
    const place = places[number], [low, high] = place.level;
    drawSpawns({...place, name, map: 0, text: `${place.zoneName}, level ${low === high ? low : `${low} to ${high}`}. ${place.dots.length} spawn points, most at ${place.squares.join(", ")}. Not checked in the game.`,
      send: place.route && {destination: place.route}});
  };
  // Start with the zone you are in.
  const first = Math.max(0, places.findIndex(p => p.zone === view?.zone));
  options("spawnzone", places.map((p, i) => [p.zoneName, i]), first, draw);
  options("spawnfloor", [], 0);
  startSpawns(name, address);
  draw(first);
}
// The map behind a link, only to look at.
let wanted = null;
window.showMaps = (name, maps) => {
  const draw = number => {
    const m = maps[number];
    drawSpawns({...m, send: {destination: [name, m.number]}});
  };
  options("spawnzone", [], 0);
  options("spawnfloor", maps.map((m, i) => [m.title, i]), 0, draw);
  startSpawns(name, wanted);
  draw(0);
};
// Something from the search. The app sends one zone at a time.
window.showPlace = found => {
  const draw = number => {
    const m = found.maps[number];
    drawSpawns({...m, name: found.name, picture: found.picture, zone: found.zone, zoneName: found.zones.find(([id]) => id === found.zone)[1], to: m.route?.label,
      send: m.route && {go: m.route.to}});
  };
  options("spawnzone", found.zones.map(([id, name]) => [name, id]), found.zone, zone => send({look: [found.kind, found.name, zone]}));
  // Start with the map you are on.
  const first = Math.max(0, found.maps.findIndex(m => view?.zone === found.zone && m.map === view.map));
  options("spawnfloor", found.maps.map((m, i) => [m.title, i]), first, draw);
  startSpawns(found.name, found.wiki);
  draw(first);
};
function options(id, rows, value, change) {
  $(`${id.replace("zone", "")}pick`).hidden = rows.length < 2;
  $(id).replaceChildren(...rows.map(([text, v]) => { const o = make("option", text); o.value = v; return o; }));
  $(id).value = value;
  $(id).onchange = event => change(Number(event.target.value));
}
function startSpawns(name, address) {
  $("spawnhead").textContent = name;
  $("spawnwiki").hidden = !address;
  if (address) $("spawnwiki").href = address;
  if (!$("spawns").open) $("spawns").showModal();
}
function drawSpawns(place) {
  hunt = place;
  const picture = $("spawnpicture");
  picture.hidden = !place.picture;
  if (place.picture) {
    picture.setAttribute("aria-label", `Picture of ${place.name}`);
    picture.classList.remove("big");
    $("spawnpictureimg").src = `model/${place.picture}.png`;
  }
  $("spawntext").textContent = place.text;
  $("spawnmap").setAttribute("aria-label", `Map of ${place.zoneName}` + (place.dots.length ? ` with ${place.dots.length} places` : ""));
  $("spawnmap").style.display = place.map === null ? "none" : "";
  $("spawnnomap").hidden = place.map !== null;
  $("spawnimg").removeAttribute("href");      // so a missing image is noticed again
  if (place.map !== null) $("spawnimg").setAttribute("href", `map/${place.zone}-${place.map}.png`);
  $("spawnboxes").replaceChildren(...(place.boxes ?? []).map(([x, y]) => {
    const box = document.createElementNS("http://www.w3.org/2000/svg", "rect");
    for (const [key, value] of Object.entries({x, y, width: 32, height: 32})) box.setAttribute(key, value);
    return box;
  }));
  $("spawndots").replaceChildren(...place.dots.map(([x, y]) => {
    const dot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    dot.setAttribute("cx", x);
    dot.setAttribute("cy", y);
    return dot;
  }));
  $("spawnroute").hidden = !place.send;
  $("spawnroute").textContent = `Route to ${place.to}`;
  $("spawnroute").onclick = () => { $("spawns").close(); follow(place.send); };
  lineUp($("spawnmap"), place.zone, place.map);
  markSpawns();
}
// Dots and your arrow keep their size on screen. The arrow follows you while the map is open.
function markSpawns() {
  if (!$("spawns").open) return;
  spawnZoom.on(`${hunt.zone} ${hunt.map} ${hunt.name}`);
  const box = spawnZoom.box();
  $("spawnmap").setAttribute("viewBox", box.join(" "));
  const scale = box[2] / ($("spawnmap").clientWidth || 512), me = view?.zone === hunt.zone && view.map === hunt.map && view.me;
  const text = coords(me, $("spawnmap"), box);
  $("spawncoords").hidden = !text || $("spawnmap").style.display === "none";
  $("spawncoords").textContent = text;
  $("spawndots").style.setProperty("--scale", scale);
  $("spawnmap").style.setProperty("--scale", scale);
  drawMarks($("spawnmap"), hunt.zone, hunt.map, scale);
  $("spawnme").style.display = me ? "" : "none";
  if (me) $("spawnme").setAttribute("transform", `translate(${me.at.join(" ")}) rotate(${me.turn}) scale(${scale})`);
}

// The search: the app sends the names that fit what was typed so far.
let rows = [], at = 0, shown = null, eager = false;      // shown: the text the rows belong to; eager: Enter came before they did
function openFind() {
  if (document.querySelector("dialog[open]")) return;
  $("find").showModal();
  $("findtext").select();
  ask();
}
function ask() {
  eager = false;
  send({search: $("findtext").value});
}
window.showFound = (text, found) => {
  if (text !== $("findtext").value) return;     // more was typed meanwhile
  rows = found;
  shown = text;
  $("findrows").replaceChildren(...rows.map((r, i) => {
    const row = make("li");
    row.id = `found${i}`;
    row.setAttribute("role", "option");
    row.append(make("b", r.name), make("small", r.note));
    row.onclick = () => choose(i);
    row.onmousemove = () => { if (at !== i) mark(i); };
    return row;
  }));
  $("findrows").hidden = !rows.length;
  $("findtext").setAttribute("aria-expanded", rows.length > 0);
  $("findnone").textContent = rows.length ? "" : text.trim() ? "Nothing found." : "Type a part of a name.";
  mark(0);
  $("findrows").scrollTop = 0;
  if (eager) choose(0);
};
function mark(number) {
  at = number;
  [...$("findrows").children].forEach((row, i) => row.setAttribute("aria-selected", i === at));
  if (rows.length) $("findtext").setAttribute("aria-activedescendant", `found${at}`);
  else $("findtext").removeAttribute("aria-activedescendant");
}
function choose(number) {
  const r = rows[number];
  if (!r) return;
  $("find").close();
  if (r.kind !== "quest") return send({look: [r.kind, r.key, null]});
  send({quest: r.key, ...page && {page: ""}});
  document.querySelector("main").scrollTop = 0;
}
function openMenu(link, name, address, open = []) {
  const menu = $("menu"), wiki = make("a", "Open BG Wiki");
  wiki.href = address;
  wiki.onclick = () => menu.hidePopover();
  menu.replaceChildren(...open.map(([id, label]) => {
    const state = view.progressed?.[id], button = make("button", `Open ${label}${state === "done" ? " (completed)" : state === "now" ? " (you are on it)" : ""}`);
    button.onclick = () => { menu.hidePopover(); follow({quest: id}); };
    return button;
  }), ...(routes[name] || []).map((label, i) => {
    const button = make("button", `Route to ${label}`);
    button.onclick = () => { menu.hidePopover(); follow({destination: [name, i]}); };
    return button;
  }), ...(routes[name] ? [mapButton(link, name, address)] : []), wiki);
  menu.showPopover();
  beside(menu, link);
  menu.firstChild.focus();
}
function mapButton(link, name, address) {
  const button = make("button", "View map");
  button.onclick = () => {
    $("menu").hidePopover();
    wanted = address;
    const row = link.closest("#steps > li");       // then the map marks that step's square
    send({maps: name, step: row && [...row.parentNode.children].indexOf(row)});
  };
  return button;
}
// Below the link or button, or above it when there is no room.
function beside(popover, node) {
  const at = node.getClientRects()[0], box = popover.getBoundingClientRect();
  const top = at.bottom + 4 + box.height > innerHeight - 8 ? at.top - 4 - box.height : at.bottom + 4;
  popover.style.left = `${Math.max(8, Math.min(at.left, innerWidth - box.width - 8))}px`;
  popover.style.top = `${Math.max(8, top)}px`;
}

// A small "?" that explains how to find out if you have a teleporter: on hover, focus or click.
function help(ask) {
  const button = make("button", "?", "help"), hide = () => $("tip").hidePopover();
  button.dataset.key = `help ${ask.id}`;
  button.setAttribute("aria-label", `How to check: ${ask.name}`);
  button.setAttribute("aria-describedby", "tip");
  button.onmouseenter = button.onfocus = button.onclick = () => {
    const [read, look] = ask.check;
    $("tip").replaceChildren(make("b", "Let the app check"), make("p", read), make("b", "Check it yourself"), make("p", look));
    $("tip").showPopover();
    beside($("tip"), button);
  };
  button.onmouseleave = button.onblur = hide;
  button.onkeydown = event => { if (event.key === "Escape") hide(); };
  return button;
}
// Words before a name that say it is a quest or mission.
const CALLED = /(?:(?:mission|quest)s?(?: is| called)?,?|Next is) $/i;
function linked(text) {
  if (!known) return [text];
  const pieces = text.split(known);
  return pieces.map((piece, i) => {
    if (!(i % 2)) return piece;
    const name = piece.replace("(S)", "[S]"), quest = Object.hasOwn(quests, name) ? quests[name] : null;     // the wiki writes (S)
    const asQuest = !!quest && (!quest.strict || CALLED.test(pieces[i - 1]));
    const address = Object.hasOwn(links, name) ? links[name] : asQuest ? quest.url : null;
    return address ? anchor(piece, address, name, asQuest) : piece;
  });
}
// A ✓ behind quests and missions you finished, a ◆ behind the ones you are on.
function markQuests(states = {}) {
  for (const a of document.querySelectorAll("a[data-quest]")) {
    const found = a.dataset.quest.split(" ").map(id => states[id]);
    a.classList.toggle("completed", found.includes("done"));
    a.classList.toggle("underway", !found.includes("done") && found.includes("now"));
  }
}
function write(id, text) {
  part(id, text, () => $(id).replaceChildren(...linked(text)));
}

// The run against the clock: counted down here, so it moves between the app's updates.
function drawTimer() {
  const limit = view?.timer;
  $("timer").hidden = !limit;
  if (!limit) return;
  const all = limit.minutes * 60, left = Math.max(0, Math.ceil(limit.ends - Date.now() / 1000));
  const clock = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  const [time, words, bar] = $("timer").children;
  time.textContent = left ? `${clock(left)} left` : "Time is up";
  words.textContent = `${clock(all - left)} of ${limit.minutes}:00 gone`;
  bar.max = all;
  bar.value = all - left;
  $("timer").classList.toggle("late", left <= 300);
}
setInterval(drawTimer, 1000);

// Marks for quests and steps that need a new day.
const WAITS = {game: ["⏳", "= you have to wait for a new game day"], earth: ["📅", "= you have to wait for a new real day (midnight in Japan)"],
  hours: ["🕐", "= this works only at some hours of the game's day"]};

// The extra step icons (a setting): another zone, a battle, something to bring, a wait and the cutscene's length.
const HALF = '<path d="M-5 0A5 5 0 0 1 3.5-3.5" fill="none" stroke="#6db6ff" stroke-width="1.8"/><path d="M5.8-1.2 1.4-2 5-5.8Z" fill="#6db6ff"/>';
const SWORD = '<path d="M-5.5-5.5 3 3" stroke="#eee9dc" stroke-width="1.8" stroke-linecap="round"/><path d="M1 5 5 1M3.5 3.5 5.8 5.8" stroke="#ff7a5c" stroke-width="1.6" stroke-linecap="round"/>';
const SACK = '<path d="M-2.5-2.5V-4A2.5 2.5 0 0 1 2.5-4V-2.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M-5.5-2.5H5.5L4.5 6H-4.5Z" fill="currentColor" stroke="currentColor" stroke-linejoin="round"/>';
const SIGNS = {
  travel: `${HALF}<g transform="rotate(180)">${HALF}</g>`,
  fight: `${SWORD}<g transform="scale(-1 1)">${SWORD}</g>`,
  bag: SACK,
  wait: '<path d="M-4.5-6H4.5M-4.5 6H4.5" stroke="#eee9dc" stroke-width="1.6" stroke-linecap="round"/><path d="M-3.5-5.5C-3.5-2-1-1.5-.5 0-1 1.5-3.5 2-3.5 5.5H3.5C3.5 2 1 1.5 .5 0 1-1.5 3.5-2 3.5-5.5Z" fill="none" stroke="#ffc24d" stroke-width="1.3" stroke-linejoin="round"/><path d="M-2.5 5.2 0 2.5 2.5 5.2Z" fill="#ffc24d"/>',
  time: '<circle r="5.6" fill="none" stroke="#a9b0b3" stroke-width="1.4"/><path d="M0-3.2V0L2.4 1.6" fill="none" stroke="#eee9dc" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>',
};
function signs(found) {
  const box = make("span", undefined, "signs");
  for (const [key, title] of [["travel", "Another zone"], ["fight", "A battle"], ["bag", found.bag === "ready" ? "In your inventory" : "Something to bring"],
    ["wait", `Wait: ${found.wait}`], ["time", `Cutscene: ${found.time}`]]) {
    if (!found[key]) continue;
    const sign = make("span", undefined, found[key] === "ready" ? "ok" : "");
    sign.innerHTML = `<svg viewBox="-7 -7 14 14" aria-hidden="true">${SIGNS[key]}</svg>`;
    sign.title = title;
    sign.setAttribute("role", "img");
    sign.setAttribute("aria-label", title);
    if (key === "wait" || key === "time") sign.append(found[key]);
    box.append(sign);
  }
  return box;
}

// Who the step says to talk to, and what to say to the one you are talking to.
function drawTalk(v) {
  $("tally").hidden = !v.tally;
  write("tally", v.tally || "");
  $("tally").classList.toggle("ok", v.tallied);
  $("talk").hidden = !v.talk?.length;
  part("talk", v.talk, () => $("talk").replaceChildren(make("b", "Who to talk to"), ...(v.talk || []).map(one => {
    const row = make("div"), text = make("span", `${one.label}, ${one.gives}`);
    if (one.route) {
      const go = make("button", "Route");
      go.setAttribute("aria-label", `Route to ${one.name}`);
      go.onclick = () => follow({destination: one.route});
      row.append(go);
    }
    row.append(text, ...(one.needs || []).map(need => {
      const line = make("small");
      line.append(`${need.count > 1 ? `${need.count} × ` : ""}`, anchor(need.name, need.url),
        make("span", ` ${need.where}`, `where ${need.ready ? "ok" : need.missing ? "" : "elsewhere"}`));
      return line;
    }), ...one.say.map(line => make("small", line)));
    return row;
  })));
  $("talking").hidden = !v.talking;
  part("talking", v.talking, () => {
    const one = v.talking;
    if (one) $("talking").replaceChildren(make("b", `${one.name}, ${one.gives}`), ...one.say.map(line => make("div", line)));
  });
}

function drawText(v) {
  part("clock", v.clock, () => { $("timesclock").textContent = v.clock; });
  drawTimes(v.timers);
  drawBar(v);
  drawTimer();
  write("head", v.head);
  $("wait").hidden = !v.wait;
  if (v.wait) {
    $("wait").classList.toggle("dawned", !!v.wait.dawned);
    $("wait").firstChild.textContent = `${v.wait.dawned ? "🌅" : "⏳"} ${v.wait.head}`;
    $("wait").lastChild.textContent = v.wait.text;
  }
  write("text", v.text);
  $("length").textContent = v.length || "";
  $("unload").hidden = !v.fastcs && !v.fastcsOff;
  // Unloaded from here: the button to load it stays, also when the step that asked for it is done.
  part("unload", (v.fastcs || v.fastcsOff) && [v.sendCommands, v.fastcsOff], () => $("unload").replaceChildren(
    ...v.fastcsOff ? ["FastCS is unloaded. ", ...command("//lua load fastcs", true)]
      : ["FastCS can get in the way here. Before the cutscene: ", ...command("//lua unload fastcs", v.sendCommands),
         " Afterwards: ", ...command("//lua load fastcs", v.sendCommands)]));
  $("gathers").hidden = !v.gathers;
  $("noquote").hidden = !v.noQuote;
  $("quote").hidden = !v.quote;
  part("quote", v.quote, () => {
    const q = v.quote;
    if (!q) return;
    const words = make("blockquote"), credit = make("figcaption"), page = make("a", q.page), licence = make(q.licence.url ? "a" : "span", q.licence.name);
    words.append(...q.text.split("\n").map(line => {
      const row = make("div"), depth = line.match(/^\u2003*/)[0].length;
      row.append(...linked(line.slice(depth)));
      if (line[depth] === "•") { row.style.paddingLeft = `${depth * 1.2 + 0.8}em`; row.style.textIndent = "-0.8em"; }
      return row;
    }));
    page.href = q.url;
    if (q.licence.url) licence.href = q.licence.url;
    credit.append("From BG Wiki: ", page, ", ", licence, q.changed ? `. Changed: ${q.changed}.` : ". Not changed.");
    $("quote").replaceChildren(words, credit);
  });
  drawTalk(v);
  drawTrip(v);
  $("eyebrow").textContent = v.quest ? `${v.label} - ${v.quest}` : "";
  part("name", [v.label, v.quest], () => $("name").replaceChildren(`${v.label}: `, anchor(v.quest, v.wiki)));
  $("about").textContent = v.about;
  $("finished").hidden = !v.finished;
  $("finished").textContent = v.finished;
  $("needs").hidden = !v.needs.length;
  part("needs", v.needs, () => $("needs").replaceChildren("First finish: ",
    ...v.needs.flatMap((name, i) => [i ? ", " : "", Object.hasOwn(quests, name) ? anchor(name, quests[name].url, name, true) : name]), "."));
  $("ahead").hidden = !v.ahead;
  write("ahead", v.ahead);
  part("pick", [v.list, v.picked, v.id], () => {
    $("pick").replaceChildren(...[{id: "", name: "Next in the story"}, ...v.list].map(q => {
      const option = make("option", (q.done ? "✓ " : q.active ? "> " : "") + (q.wait && !q.done ? `${WAITS[q.wait][0]} ` : "") + q.name);
      option.value = q.id;
      if (q.wait && !q.done) option.title = WAITS[q.wait][1].slice(2);
      return option;
    }));
    $("pick").value = v.picked ? v.id : "";
  });
  part("bring", v.bring, () => $("bring").replaceChildren(...v.bring.map(b => {
    const line = make("span");
    // A line of its own: bag names are long. Only what is in the inventory can be traded.
    const any = b.any && `Bring any ${b.any}${b.missing ? ". To get one: " : ": "}`;
    line.append(any || (b.several ? "Bring several: " : b.either ? "Bring one of: " : "Bring: "), anchor(b.name, b.url),
      make("span", b.where, `where ${b.ready ? "ok" : b.missing ? "" : "elsewhere"}`));
    if (b.several) line.append(make("small", b.several));
    return line;
  })));
  $("optional").hidden = !v.optional;
  part("optional", v.optional, () => $("optional").lastChild.replaceChildren(...linked(v.optional || "")));
  const reading = v.peek !== null;
  $("reading").hidden = !reading;
  if (reading) {
    $("reading").firstChild.textContent = `Reading step ${v.peek + 1} of ${v.steps.length}. Your progress stays as it is.`;
    $("resume").hidden = !v.undo && v.current > 0;       // a finished quest has nothing to go back to
    $("readback").textContent = v.current < v.steps.length ? `Back to step ${v.current + 1}` : "Back to the end";
  }
  $("steps").hidden = !!v.bare;
  // The step's own words stand beside the map, so the list doesn't say them again; a route of your own takes their place.
  $("steps").classList.toggle("elsewhere", !!(v.destination || v.tour && !v.tour.aside));
  // Cartographer's bar under the step's name: a part for each step.
  part("stepbar", v.steps.map(s => s.state), () => $("stepbar").replaceChildren(...v.steps.length > 1 ? v.steps.map(s => make("i", undefined, s.state)) : []));
  part("steps", [v.steps, v.extras], () => {
  const focused = document.activeElement?.dataset?.key;
  $("steps").replaceChildren(...v.steps.map((s, i) => {
    const row = make("li", undefined, `${s.state}${s.read ? " read" : ""}`), words = make("span"), note = make("small");
    const number = make("button", s.state === "done" ? "✓" : i + 1);
    const box = s.state === "now" && !reading && tickBox(`Tick step ${i + 1}: ${s.title}`, {manual: i + 1});
    number.dataset.key = `step ${i}`;
    number.setAttribute("aria-label", `Read step ${i + 1}: ${s.title}${s.state === "done" ? ", done" : ""}`);
    number.setAttribute("aria-pressed", s.read);
    // The whole row reads the step, but its links keep doing their own thing.
    row.onclick = event => {
      if (event.target.closest("a, .tick") || String(getSelection())) return;
      send({peek: s.read || i === view.current ? null : i});
      document.querySelector("main").scrollTop = 0;
    };
    if (s.state === "now") row.setAttribute("aria-current", "step");
    note.append(...linked(s.note));
    if (s.wait && s.state !== "done" && !s.signs?.wait) {      // else the hourglass says it
      const mark = make("span", `${WAITS[s.wait][0]} `);
      mark.title = WAITS[s.wait][1].slice(2);
      words.append(mark);
    }
    words.append(...linked(s.title), note);
    row.append(number, words);
    if (s.signs) row.append(signs(s.signs));
    if (box) row.append(box);
    return row;
  }), ...v.extras.map((e, i) => {
    // Left to do once the quest is finished: only you can tick these.
    const row = make("li", undefined, `${e.state || "todo"} extra`), words = make("span");
    const number = make("button", e.state === "done" ? "✓" : v.steps.length + i + 1);
    number.dataset.key = `extra ${i}`;
    number.disabled = !e.state;
    number.setAttribute("aria-label", `${e.state === "done" ? "Untick" : "Tick"} optional step: ${e.title}`);
    // A click anywhere on a ticked one goes back to it; the number's click arrives here too.
    if (e.state === "done") row.onclick = event => {
      if (!event.target.closest("a") && !String(getSelection())) send({extra: i});
    };
    else number.onclick = () => send({extra: i + 1});
    words.append("Optional: ", ...linked(e.title));
    if (v.current < v.steps.length) words.append(make("small", undefined));
    words.querySelector("small")?.append(...linked(e.text));
    row.append(number, words);
    if (e.state === "now" && !reading) row.append(tickBox(`Tick optional step: ${e.title}`, {extra: i + 1}));
    return row;
  }));
  if (focused) $("steps").querySelector(`[data-key="${CSS.escape(focused)}"]`)?.focus();
  });
  $("undo").hidden = !v.undo || reading;
}

// The checkbox on the step you are on. Its label takes clicks a little around the box.
function tickBox(name, message) {
  const label = make("label", undefined, "tick"), box = make("input");
  box.type = "checkbox";
  box.title = "Tick this step";
  box.dataset.key = "tick";
  box.setAttribute("aria-label", name);
  box.onchange = () => send(message);
  label.append(box);
  return label;
}

// The bar at the bottom: what matters while you play. What isn't known yet takes no room. The rest is on the Character page.
function drawBar(v) {
  const t = v.timers;
  part("bar", [v.clock, t.day, t.moon, t.percent, v.stats.job, v.stats.bag], () => {
    $("barclock").textContent = v.clock;
    $("barday").textContent = t.day;
    $("barday").dataset.element = t.element;
    $("barmoon").textContent = `${t.moon} ${t.percent}%`;
    // Narrow windows have no room for the phase's name: an arrow says whether the moon grows.
    const short = /^(Full|New)/.exec(t.moon)?.[1] ?? (/^(Waxing|First)/.test(t.moon) ? "Moon ↑" : "Moon ↓");
    $("barmoonshort").textContent = `${short}${short.startsWith("Moon") ? "" : " "}${t.percent}%`;
    $("bartime").setAttribute("aria-label", `Vana'diel time ${v.clock}, ${t.day}, ${t.moon} ${t.percent}%. Show what is coming`);
    for (const name of ["job", "bag"]) $(`bar${name}`).textContent = v.stats[name];
  });
  const story = v.expansions.find(e => e.on);
  part("stats", [v.stats.gil, v.stats.exp, story], () => {
    const rows = [["Gil", v.stats.gil], ["Experience", v.stats.exp]].filter(([, value]) => value);
    // Done of what finishes the story, then everything. Without missions or a finale there is nothing required.
    if (story) rows.push([story.name, story.finished ? `Finished, ${story.done} of ${story.total} done in all`
      : story.required ? `${story.met} of ${story.required} needed to finish, ${story.done} of ${story.total} in all` : `${story.done} of ${story.total} done`]);
    $("profilestats").replaceChildren(...rows.length ? [sheet("Progress", rows)] : []);
  });
}

// The window behind the clock: day, moon, what comes next and the real resets.
function drawTimes(t) {
  part("times", t, () => {
    const day = d => { const name = make("span", d.name, "day"); name.dataset.element = d.element; return name; };
    const table = (head, rows) => {
      const list = make("table");
      list.append(make("caption", head), ...rows.map(cells => {
        const row = make("tr");
        row.append(...cells.map(cell => { const td = make("td"); td.append(cell); return td; }));
        return row;
      }));
      return list;
    };
    const today = make("p", undefined, "today");
    today.append(day({name: t.day, element: t.element}), ` ${t.date}`);
    const next = t.days[0];
    $("timesbody").replaceChildren(today, make("p", `${t.moon} ${t.percent}%`), make("p", `${next.name} starts in ${next.in}.`),
      table("Coming days", t.days.map(d => [day(d), d.moon, d.in, d.at])),
      table("Next moons", t.moons.map(m => [m.name, m.in, m.at])),
      table("Real time", t.resets.map(r => [r.name, r.in, r.at])));
  });
}

// The sidebar: which expansion or which of the tools is open. The expansions are a list beside their button.
let page = "";
const PAGES = ["log", "ports", "tour", "currencies", "guides", "settings", "profile", "inventory", "equipment", "upgrades"];
// One icon in the sidebar, with tabs between them.
const CHARACTER = ["profile", "inventory", "equipment", "currencies"];
function drawSide() {
  part("games", [view?.expansions, view?.expansion, page], () => {
    const focused = document.activeElement?.dataset?.key;
    const on = view?.expansions.find(e => e.on), now = $("goexpansion");
    now.textContent = on?.short ?? "All";
    now.title = on ? on.name : "Expansions";
    now.setAttribute("aria-label", on ? `${on.name}, ${on.done} of ${on.total} done. Choose an expansion` : "Choose an expansion");
    if (page) now.removeAttribute("aria-current");
    else now.setAttribute("aria-current", "page");
    const whole = make("button"), choose = expansion => {
      $("games").hidePopover();
      if (expansion !== undefined) send({expansion});
      if (page) send({page: ""});
      document.querySelector("main").scrollTop = 0;
    };
    whole.dataset.key = "game whole";
    whole.append(make("b", "The whole story"));
    if (view && !view.expansion) whole.setAttribute("aria-current", "true");
    whole.onclick = () => choose(view?.expansion ? null : undefined);
    $("games").replaceChildren(...view ? [whole] : [], ...(view?.expansions ?? []).map(e => {
      const button = make("button"), art = make("img");
      const bar = make("span", undefined, "gauge"), far = make("span", undefined, "far"), full = e.done === e.total;
      button.dataset.key = `game ${e.id}`;
      button.setAttribute("aria-label", `${e.name}, ${e.finished ? "story finished, " : ""}${e.done} of ${e.total} done`);
      if (e.on) button.setAttribute("aria-current", "true");
      // The banner from the player's game, unfolded under the one pointed at; without one the name stays.
      art.alt = "";
      art.onerror = () => art.remove();
      art.src = `banner/${e.id}.png`;
      bar.append(make("i"));
      bar.firstChild.style.width = `${100 * e.done / e.total}%`;
      far.append(bar, make("small", full ? "✓" : `${e.done}/${e.total}`));
      // The story is over, but there is more to do: a check mark, and the bar stays as it was.
      if (e.finished && !full) far.append(make("small", "✓", "over"));
      far.classList.toggle("full", full);
      button.append(make("b", e.name), far, art);
      // The one you are in: only back from a tool's page, so your chosen quest stays.
      button.onclick = () => choose(e.on ? undefined : e.id);
      return button;
    }));
    if (focused) $("games").querySelector(`[data-key="${CSS.escape(focused)}"]`)?.focus();
  });
  for (const [id, pages] of [["golog", ["log"]], ["goports", ["ports"]], ["gotour", ["tour"]], ["goupgrades", ["upgrades"]], ["goguides", ["guides"]], ["gosettings", ["settings"]], ["goprofile", CHARACTER]]) {
    if (pages.includes(page)) $(id).setAttribute("aria-current", "page");
    else $(id).removeAttribute("aria-current");
  }
}

// The bar above the target, while a route the player asked for replaces the quest's.
function drawTrip(v) {
  const t = v.tour && !v.tour.aside ? v.tour : null;
  $("trip").hidden = !v.destination && !t;
  part("trip", [t, Boolean(v.tour), v.bought], () => {
    $("tripname").replaceChildren(...t ? [make("b", "Fastest missing teleports route"), make("span", ` ${t.text}`), make("p", t.next)] : ["Your own route"]);
    $("triphave").hidden = !t?.mark;
    $("tripskip").hidden = !t?.id;
    $("triplist").hidden = !t;
    const other = v.destination && v.bought?.other, page = v.destination && v.bought?.wiki;
    $("tripother").hidden = !other;
    $("tripother").textContent = other ? other.label : "";
    $("tripother").onclick = () => follow({seller: other.seller});
    $("tripwiki").hidden = !page;
    if (page) $("tripwiki").href = page;
    $("tripback").textContent = v.tour && !t ? "Back to the teleports route" : "Back to the quest";
    $("triphave").onclick = () => send({marks: {[t.own]: true}});
    $("tripskip").onclick = () => send({tour: {skip: t.id}});
  });
}

// Teleporters in this zone the player does not have yet.
function drawClaims(v) {
  $("claims").hidden = !v.claims.length;
  part("claims", v.claims, () => {
    const list = make("ul");
    list.append(...v.claims.map(c => {
      const row = make("li"), words = make("span");
      words.append(make("b", c.name), ` ${c.how}`);
      row.append(words);
      const buttons = make("span", undefined, "acts");
      if (c.to) {
        // Pressing it again goes back to the quest.
        const button = make("button", "Route");
        button.dataset.key = `route ${c.id}`;
        button.setAttribute("aria-pressed", c.going);
        button.setAttribute("aria-label", `Route to ${c.name}`);
        button.onclick = () => { send(c.going ? {destination: null} : {claim: c.to}); document.querySelector("main").scrollTop = 0; };
        buttons.append(button);
      }
      if (c.mark) {
        const button = make("button", "I have it");
        button.setAttribute("aria-label", `I have it: ${c.name}`);
        button.onclick = () => send({marks: {[c.id]: true}});
        buttons.append(button);
      }
      row.append(buttons);
      return row;
    }));
    const focused = document.activeElement?.dataset?.key;
    $("claims").replaceChildren(make("h2", v.claims.length > 1 ? "Claim these teleporters while you are here" : "Claim this teleporter while you are here"), list);
    if (focused) $("claims").querySelector(`[data-key="${CSS.escape(focused)}"]`)?.focus();
    $("spots").replaceChildren(...v.claims.filter(c => c.at).map(c => {
      const spot = document.createElementNS("http://www.w3.org/2000/svg", "path"), title = document.createElementNS("http://www.w3.org/2000/svg", "title");
      spot.setAttribute("d", "M0-7 7 0 0 7-7 0Z");
      title.textContent = c.name;
      spot.append(title);
      return spot;
    }));
  });
}

// Only the chosen way is shown (the fastest, unless you picked another), until "More routes" is pressed.
// A command for the game, with a button that copies it, or sends it when Settings says so.
function command(text, sends) {
  const button = make("button", sends ? "Send" : "Copy", "command");
  button.setAttribute("aria-label", `${sends ? "Send to the game" : "Copy"}: ${text}`);
  button.onclick = () => !sends && window.qcCopy ? window.qcCopy(text) : send({command: text});
  return [make("code", text), " ", button];
}
let allRoutes = false, routesTo = null;
function drawTravel(v) {
  $("travel").hidden = !v.travel;
  if (v.travel && v.travel.to !== routesTo) { routesTo = v.travel.to; allRoutes = false; }
  part("travel", v.travel && [v.travel, allRoutes, v.sendCommands], () => {
    const t = v.travel;
    if (!t) return;
    const focused = document.activeElement?.dataset?.option, helped = document.activeElement?.dataset?.key;
    $("tip").hidePopover();
    const nodes = [make("h3", `${allRoutes ? "Ways" : "Way"} to ${t.to}`)];
    if (!t.options.length) nodes.push(make("p", t.locked || (t.off ? "No route with what you have switched on." : "No route known from here yet.")));
    t.options.forEach((o, i) => {
      const chosen = i === t.chosen;
      if (!chosen && !allRoutes) return;
      const note = `${o.note}. ${o.cost}.`;
      // The chosen way is spelled out; it holds links and commands, so it is no button.
      const card = make(chosen ? "div" : "button", undefined, "opt");
      card.dataset.option = i;
      if (chosen) {
        card.setAttribute("aria-current", "true");
        card.tabIndex = -1;
        const list = make("ul");
        list.append(...o.legs.map(([where, what, typed]) => {
          const li = make("li");
          li.append(make("b", where), ": ", ...linked(what));
          if (typed) li.append(" ", ...command(typed, v.sendCommands));
          return li;
        }));
        card.append(o.legs.length ? list : make("b", o.name), make("span", note));
      } else {
        card.append(make("b", o.name), make("span", note));
        card.onclick = () => { allRoutes = false; send({option: o.id}); };
      }
      nodes.push(card);
      if (o.ask) {
        const ask = make("div", undefined, "ask");
        // The "?" button stays on the line of the last word.
        const words = `Do you have ${o.ask.name}?`, cut = words.lastIndexOf(" ") + 1, last = make("span", words.slice(cut), "last");
        const question = make("span", words.slice(0, cut));
        last.append(help(o.ask));
        question.append(last);
        ask.append(question, choice(o.ask.id, null, o.ask.name));
        nodes.push(ask);
      }
    });
    if (t.wait) nodes.push(make("div", t.wait, "ask"));
    if (t.warp) {
      const warp = make("div", undefined, "ask"), set = make("button", "Set it");
      set.onclick = () => { send({page: "ports"}); };
      warp.append(make("span", t.warp), set);
      nodes.push(warp);
    }
    const row = make("div", undefined, "row");
    if (t.options.length > 1) {
      const more = make("button", allRoutes ? "Fewer routes" : `More routes (${t.options.length - 1})`);
      more.setAttribute("aria-expanded", allRoutes);
      more.dataset.key = "more";
      more.onclick = () => { allRoutes = !allRoutes; drawTravel(v); };
      row.append(more);
    }
    const mine = make("button", "My teleporters");
    mine.onclick = () => send({page: "ports"});
    row.append(mine);
    nodes.push(row);
    $("travel").replaceChildren(...nodes);
    if (helped) $("travel").querySelector(`[data-key="${CSS.escape(helped)}"]`)?.focus();
    if (focused !== undefined) $("travel").querySelector(`[data-option="${focused}"]`)?.focus();
  });
}

// Two buttons. Pressing the pressed one again forgets the answer.
function choice(id, have, name, marked = true) {
  const box = make("span", undefined, "choice");
  [["Have", true], ["Don't have", false]].forEach(([text, value]) => {
    const button = make("button", text);
    button.setAttribute("aria-pressed", have === value);
    button.setAttribute("aria-label", `${text}: ${name}`);
    button.dataset.key = `${id} ${value}`;
    button.onclick = () => send({marks: {[id]: have === value && marked ? null : value}});
    box.append(button);
  });
  return box;
}

// On or Off: whether routes may go by this kind of travel.
function use(kind, off, name) {
  const box = make("span", undefined, "choice");
  [["On", true], ["Off", false]].forEach(([text, on]) => {
    const button = make("button", text);
    button.setAttribute("aria-pressed", on !== off);
    button.setAttribute("aria-label", `${name} in routes: ${text}`);
    button.dataset.key = `use ${kind} ${text}`;
    button.onclick = () => send({use: [kind, on]});
    box.append(button);
  });
  return box;
}
let ports = null;
const opened = new Set();
window.openPage = name => {
  const tabs = $("tabs"), onTab = tabs.contains(document.activeElement);
  page = name;
  drawSide();
  for (const name of PAGES) $(name).hidden = page !== name;
  $("tip").hidePopover();
  document.querySelector("main").hidden = Boolean(page);
  tabs.hidden = !CHARACTER.includes(page);
  if (!tabs.hidden) {
    $(page).querySelector(".bar").after(tabs);
    for (const tab of tabs.children) tab.toggleAttribute("aria-current", tab.dataset.page === page);
  }
  if (onTab && !tabs.hidden) tabs.querySelector("[aria-current]").focus();
  if (!page && view) { jump(); zoom(view); }
};
// Checkboxes that are nothing but a setting of the same name.
const SETTINGS = [["zoomroute", "zoomRoute"], ["zoomclose", "zoomClose"], ["onfoot", "dangersOnFoot"], ["superwarp", "superwarp"], ["fastcs", "fastcs"], ["sendcommands", "sendCommands"], ["warpcheck", "warpRing"], ["ringcheck", "rings"], ["timing", "timing"], ["countslow", "countSlow"], ["countfast", "countFast"]];
window.showSettings = now => {
  if (document.documentElement.dataset.style !== now.style) {
    document.documentElement.dataset.style = now.style;
    window.onresize();      // the map changed size
  }
  $("style").value = now.style;
  $("wording").value = now.wording;
  $("version").textContent = now.version;
  $("reportnote").textContent = now.reportNote;
  $("notify").checked = now.notify;
  $("savemaps").checked = now.saveMaps;
  $("dangerous").checked = now.dangers;
  $("stepicons").checked = now.stepIcons;
  $("speednote").textContent = now.speedNote;
  if (document.activeElement !== $("wpm")) $("wpm").value = now.wpm ?? "";
  for (const [id, key] of SETTINGS) $(id).checked = now[key];
  $("zoomclosepick").hidden = !now.zoomRoute;
};
// What the character has, as of the last time the game's menus were opened.
let currencies = null;
window.showCurrencies = list => { currencies = list; drawCurrencies(); };
function drawCurrencies() {
  if (!currencies) return;
  $("currenciesseen").textContent = currencies.seen.map(m => `${m.menu}: ${m.at ? `seen ${m.at}` : "not seen yet"}`).join(" · ");
  const all = $("currenciesall").checked;
  const table = (name, rows) => {
    const box = make("table"), body = make("tbody");
    for (const [what, amount] of rows) {
      const row = make("tr");
      row.append(make("td", what), make("td", amount.toLocaleString("en")));
      body.append(row);
    }
    box.append(make("caption", name), body);
    return box;
  };
  const tables = currencies.gil === null ? [] : [table("Money", [["Gil", currencies.gil]])];
  for (const g of currencies.groups) {
    const rows = g.rows.filter(([, amount]) => all || amount);
    if (rows.length) tables.push(table(g.name, rows));
  }
  $("currencieslist").replaceChildren(...tables);
}
// A table with a title: what on the left, the figures right of it.
function sheet(name, rows, head) {
  const box = make("table"), body = make("tbody");
  const line = (cells, tag) => {
    const row = make("tr");
    row.append(...cells.map(cell => make(tag, typeof cell === "number" ? cell.toLocaleString("en") : cell)));
    return row;
  };
  box.append(make("caption", name));
  if (head) box.append(line(head, "th"));
  body.append(...rows.map(cells => line(cells, "td")));
  box.append(body);
  return box;
}
const UNSEEN = "Nothing from the game yet. Load the add-on (version 0.8 or later) and log in.";

window.showProfile = c => {
  if (!c.known) return $("profilebody").replaceChildren(make("p", UNSEEN, "note"));
  const nodes = [make("h2", c.name)];
  if (c.title) nodes.push(make("p", c.title, "note"));
  if (c.facts.length) nodes.push(sheet("Overview", c.facts));
  if (c.jobs.length) nodes.push(sheet("Jobs", c.jobs.map(j => [j.now ? `${j.name} (${j.now})` : j.name, j.level, j.master || "", j.points, j.spent]),
    ["Job", "Level", "Master", "JP", "Spent"]));
  nodes.push(...c.skills.map(g => sheet(g.name, g.rows)));
  if (c.merits.length) nodes.push(sheet("Merits", c.merits));
  if (c.ascension) nodes.push(sheet("Trust Ascension", c.ascension));
  if (c.trusts.length) {
    const box = make("details");
    box.id = "trusts";
    box.open = $("trusts")?.open ?? false;
    box.append(make("summary", `Alter egos (${c.trusts.length})`), make("p", c.trusts.join(", "), "note"));
    nodes.push(box);
  }
  if (c.missing.length) nodes.push(make("p", `Not sent by the game yet: ${c.missing.join(", ")}. Change zones once.`, "note"));
  $("profilebody").replaceChildren(...nodes);
};

// An item's icon from the game, with its name and description on hover or focus.
function tile(item, label) {
  const box = make("button", undefined, "item"), hide = () => $("tip").hidePopover();
  box.setAttribute("aria-label", `${label ? `${label}: ` : ""}${item ? item.name : "empty"}${item?.count > 1 ? `, ${item.count}` : ""}${item?.keep ? `. ${item.keep}` : ""}${item?.sell ? `. ${item.sell}` : ""}${item?.junk ? `. ${item.junk}` : ""}`);
  if (!item) return box;
  box.classList.toggle("sell", Boolean(item.sell));
  box.classList.toggle("junk", Boolean(item.junk));
  box.classList.toggle("keep", Boolean(item.keep));
  const icon = make("img");
  icon.src = `item/${item.id}.png`;
  icon.alt = "";
  icon.onerror = () => icon.replaceWith(make("span", item.name.slice(0, 2)));
  box.append(icon);
  if (item.count > 1) box.append(make("small", item.count));
  box.onmouseenter = box.onfocus = box.onclick = () => {
    $("tip").replaceChildren(make("b", item.name), ...item.text ? [make("p", item.text)] : [], ...item.keep ? [make("p", item.keep)] : [], ...item.sell ? [make("p", item.sell)] : [], ...item.junk ? [make("p", item.junk)] : []);
    $("tip").showPopover();
    beside($("tip"), box);
  };
  box.onmouseleave = box.onblur = hide;
  return box;
}

let bags = null, advice = null, split = [], sells = [], junk = [];
const closed = new Set();
window.showInventory = list => { bags = list.bags; advice = list.advice; split = list.split; sells = list.sells || []; junk = list.junk || []; $("junk").checked = Boolean(list.junkOn); priceChoice(list.prices); drawBags(); };
// The server to show Auction House prices of, off until chosen, and from how much an item gets a blue border.
function priceChoice(p) {
  const fill = (id, first, values, title, chosen) => {
    const list = $(id);
    if (list.length !== first.length + values.length) list.replaceChildren(...first, ...values.map(v => new Option(title(v), v)));
    list.value = chosen;
  };
  fill("ahserver", [new Option("Off", "")], p.servers, v => v, p.server);
  fill("ahlimit", [], p.limits, v => `${v.toLocaleString("en")} gil`, p.limit);
  $("ahdaily").checked = p.daily;
  $("ahnote").textContent = p.note;
  $("ahnote").hidden = !p.note;
}
// A list above the bags: each item's picture, name and the lines of what there is to say about it.
function stackList(key, title, count, rows, lines, words) {
  const box = make("details"), head = make("summary"), list = make("ul");
  head.append(make("b", title), make("span", count));
  box.open = Boolean(words) || !closed.has(key);
  head.onclick = () => { if (!words) closed[box.open ? "add" : "delete"](key); };
  list.append(...rows.map(i => {
    const row = make("li"), text = make("div");
    text.append(make("b", i.name), ...lines(i).map(line => make("small", line)));
    row.append(tile(i), text);
    return row;
  }));
  box.append(head, list);
  return box;
}
function drawBags() {
  if (!bags) return;
  $("tip").hidePopover();
  $("gather").textContent = advice || "";
  $("gather").hidden = !advice;
  if (!bags.length) return $("bags").replaceChildren(make("p", UNSEEN, "note"));
  const words = $("itemfilter").value.trim().toLowerCase();
  const found = bags.flatMap(bag => {
    const items = bag.items.filter(i => !words || i.name.toLowerCase().includes(words));
    if (words && !items.length) return [];
    const box = make("details"), head = make("summary"), grid = make("div", undefined, "items");
    head.append(make("b", bag.name), make("span", `${bag.used} of ${bag.size}`));
    box.open = Boolean(words) || !closed.has(bag.key);
    head.onclick = () => { if (!words) closed[box.open ? "add" : "delete"](bag.key); };
    grid.append(...items.map(i => tile(i)));
    box.append(head, grid);
    return [box];
  });
  const dear = sells.filter(i => !words || i.name.toLowerCase().includes(words));
  if (dear.length) found.unshift(stackList("sells", "Sells well on the Auction House", `${dear.length} item${dear.length > 1 ? "s" : ""}`,
    dear, i => [i.price, i.where], words));
  const useless = junk.filter(i => !words || i.name.toLowerCase().includes(words));
  if (useless.length) found.unshift(stackList("junk", "Items to sell or drop", `${useless.length} item${useless.length > 1 ? "s" : ""}`,
    useless, i => [i.why, i.where], words));
  const apart = split.filter(i => !words || i.name.toLowerCase().includes(words));
  if (apart.length) {
    const slots = apart.reduce((sum, i) => sum + i.slots, 0);
    found.unshift(stackList("split", "Stacks in more than one bag", `frees ${slots} slot${slots > 1 ? "s" : ""}`, apart, i => [i.where], words));
  }
  $("bags").replaceChildren(...found.length ? found : [make("p", "Nothing found.", "note")]);
}

window.showEquipment = e => {
  $("tip").hidePopover();
  if (!e.known) return $("worn").replaceChildren(make("p", UNSEEN, "note"));
  const grid = make("div", undefined, "slots");
  grid.append(...e.slots.map(s => tile(s.item, s.slot)));
  $("worn").replaceChildren(grid, sheet("Worn", e.slots.map(s => [s.slot, s.item?.name ?? "–"])));
};

// What the character can still get. Sections stay open or closed while the list changes.
let upgrades = null;
const unfolded = new Set();
window.showUpgrades = list => { upgrades = list; drawUpgrades(); };
function upgrade(r, from) {
  if (r.gear) return gearSet(r, from);
  const item = make("li", undefined, r.done ? "done" : r.done === false ? "" : "unknown"), head = make("div"), name = make("b", r.name);
  if (r.route) {       // a map you miss: its name leads to where it is got
    const link = make("a", r.name);
    link.href = r.wiki;
    link.title = "Route to where you get it";
    link.dataset.key = `get ${r.name}`;
    link.onclick = event => { event.preventDefault(); follow({seller: r.name}); };
    name.replaceChildren(link);
  }
  head.append(name, make("span", r.note));
  item.append(head);
  if (r.need) item.append(make("p", r.need));
  if (r.items.length) {
    const list = make("ul");
    for (const [name, carried] of r.items) list.append(make("li", `${carried ? "✓" : "○"} ${name}${carried ? " (carried)" : ""}`, carried ? "ok" : ""));
    item.append(list);
  }
  const row = make("div", undefined, "row");
  if (r.quest) {
    const button = make("button", "Open quest");
    button.dataset.key = `open ${r.name}`;
    button.setAttribute("aria-label", `Open the quest for ${r.name}`);
    button.onclick = () => { send({quest: r.quest, page: ""}); document.querySelector("main").scrollTop = 0; };
    row.append(button);
  }
  if (r.wiki) {
    const link = make("a", "BG Wiki");
    link.href = r.wiki;
    link.setAttribute("aria-label", `BG Wiki: ${r.name}`);
    row.append(link);
  }
  item.append(row);
  return item;
}
// One place a piece comes from: the quest, or the way to who has it.
function gearSource([said, note, kind, key, zone]) {
  const item = make("li", said);
  if (note) item.append(make("p", note));
  if (kind) {
    const button = make("button", kind === "quest" ? "Open quest" : "Where and how to get there");
    button.setAttribute("aria-label", `${button.textContent}: ${said}`);
    button.onclick = kind === "quest" ? () => { send({quest: key, page: ""}); document.querySelector("main").scrollTop = 0; }
      : () => send({look: [kind, key, zone || null]});
    item.append(button);
  }
  return item;
}
// A piece of a set: closed to its name, open to where it comes from.
function gearPiece([name, owned], set, from) {
  const item = make("li"), box = make("details"), head = make("summary"), list = make("ul");
  const key = `piece ${set} ${name}`, about = from?.[name] ?? {from: []};
  head.dataset.key = key;
  head.className = owned ? "ok" : "";
  head.append(make("b", `${owned ? "✓" : "○"} ${name}`));
  box.open = unfolded.has(key);
  head.onclick = () => unfolded[box.open ? "delete" : "add"](key);
  list.append(...about.from.map(gearSource));
  const link = make("a", "BG Wiki");
  link.href = about.wiki;
  link.setAttribute("aria-label", `BG Wiki: ${name}`);
  box.append(head, about.from.length ? list : make("p", "Where it comes from is not in the guide's data."), link);
  item.append(box);
  return item;
}
// A gear set: closed to its name and how many pieces you have.
function gearSet(r, from) {
  const item = make("li"), box = make("details"), head = make("summary"), list = make("ul"), key = `gear ${r.name}`;
  head.dataset.key = key;
  head.append(make("b", r.name), make("span", r.note));
  box.open = unfolded.has(key);
  head.onclick = () => unfolded[box.open ? "delete" : "add"](key);
  box.append(head);
  if (r.need) box.append(make("p", r.need));
  list.append(...r.items.map(piece => gearPiece(piece, r.name, from)));
  const link = make("a", "BG Wiki");
  link.href = r.wiki;
  link.setAttribute("aria-label", `BG Wiki: ${r.name}`);
  box.append(list, link);
  item.append(box);
  return item;
}
function drawUpgrades() {
  if (!upgrades) return;
  if (!upgrades.known) return $("upgradeslist").replaceChildren(make("p", UNSEEN, "note"));
  const all = $("upgradesall").checked, focused = document.activeElement?.dataset?.key;
  $("keepinventory").checked = upgrades.places.inventory;
  $("keepstorage").checked = upgrades.places.storage;
  const nodes = upgrades.sections.map(s => {
    const box = make("details"), head = make("summary"), have = s.rows.filter(r => r.done).length;
    const unknown = s.rows.filter(r => r.done === null).length;
    const count = !s.counted ? "" : unknown === s.rows.length ? "not known yet" : `${have} of ${s.rows.length}` + (unknown ? `, ${unknown} not known` : "");
    head.dataset.key = s.id;
    head.append(make("b", s.name), make("span", count));
    box.open = unfolded.has(s.id);
    head.onclick = () => unfolded[box.open ? "delete" : "add"](s.id);
    box.append(head);
    if (s.note) box.append(make("p", s.note, "note"));
    const rows = s.rows.filter(r => all || !s.counted || !r.done);
    const list = make("ul");
    list.append(...rows.map(r => upgrade(r, s.from)));
    box.append(rows.length ? list : make("p", "Nothing missing.", "note"));
    return box;
  });
  if (upgrades.missing.length) nodes.push(make("p", `Not sent by the game yet: ${upgrades.missing.join(", ")}.`, "note"));
  $("upgradeslist").replaceChildren(...nodes);
  if (focused) $("upgradeslist").querySelector(`[data-key="${CSS.escape(focused)}"]`)?.focus();
}

// The quests and missions under way, and Records of Eminence. A record folds open and stays so while the list changes.
const readRecords = new Set();
window.showLog = log => {
  const focused = document.activeElement?.dataset?.key;
  const {quests, records} = log;
  $("questlog").replaceChildren(...quests.note ? [make("p", quests.note, "note")] : [], ...quests.groups.flatMap(g => {
    const list = make("ul");
    list.append(...g.rows.map(q => {
      const row = make("li"), button = make("button", q.name);
      button.dataset.key = `log ${q.id}`;
      button.onclick = () => { send({quest: q.id, page: ""}); document.querySelector("main").scrollTop = 0; };
      row.append(button);
      if (q.mission) row.append(make("small", "mission"));
      return row;
    }));
    return [make("h2", g.name), list];
  }));
  $("records").replaceChildren(...records.notes.map(text => make("p", text, "note")), ...records.groups.flatMap(g => {
    const rows = g.rows.map(r => {
      const box = make("details"), head = make("summary");
      head.dataset.key = `record ${r.id}`;
      head.append(make("b", r.name), make("span", r.right));
      box.open = readRecords.has(r.id);
      head.onclick = () => readRecords[box.open ? "delete" : "add"](r.id);
      box.append(head, ...r.locked ? [make("p", r.locked, "note")] : [], ...r.lines.map(line => make("p", line)), ...r.gives ? [make("p", r.gives, "note")] : []);
      return box;
    });
    return [...g.name ? [make("h2", g.name)] : [], ...g.note ? [make("p", g.note, "note")] : [], ...rows];
  }));
  if (focused) $("log").querySelector(`[data-key="${CSS.escape(focused)}"]`)?.focus();
};
function logTab(name) {
  for (const [tab, box] of [["quests", "questlog"], ["records", "recordlog"]]) {
    $(`log${tab}`).setAttribute("aria-pressed", tab === name);
    $(box).hidden = tab !== name;
  }
}
for (const tab of ["quests", "records"]) $(`log${tab}`).onclick = () => logTab(tab);
$("recordfilter").oninput = () => send({records: $("recordfilter").value});

window.showPorts = list => { ports = list; drawPorts(); };
function drawPorts() {
  if (!ports) return;
  const focused = document.activeElement?.dataset?.key, words = $("filter").value.trim().toLowerCase();
  $("portsnote").textContent = "Routes only count on what you have. " + (ports.read
    ? "Most are read from the game, some only after you open the teleporter's menu once. Your own marks count first."
    : "The game has not sent your teleporters yet. Change zones once, or mark them yourself.");
  const off = kind => ports.unused.includes(kind);
  part("usewarp", ports.unused, () => $("usewarp").replaceChildren(make("span", "Use Warp in routes (ring, spell or scroll)"), use("warp", off("warp"), "Warp")));
  part("warp", [ports.homes, ports.warp], () => {
    $("warp").replaceChildren(...[["Not set", ""], ...ports.homes].map(([name, id]) => { const o = make("option", name); o.value = id; return o; }));
    $("warp").value = ports.warp;
  });
  $("groups").replaceChildren(...ports.groups.flatMap(g => {
    const rows = g.rows.filter(r => !words || `${g.name} ${r.name}`.toLowerCase().includes(words));
    if (!rows.length) return [];
    const box = make("details"), head = make("summary"), have = g.rows.filter(r => r.have).length, open = g.rows.filter(r => r.have === null).length;
    head.dataset.key = g.kind;
    head.append(make("b", g.name), make("span", (off(g.kind) ? "off, " : "") + `${have} of ${g.rows.length}` + (open ? `, ${open} not marked` : "")));
    box.open = Boolean(words) || opened.has(g.kind);
    head.onclick = () => { if (!words) opened[box.open ? "delete" : "add"](g.kind); };
    const all = make("div", undefined, "row");
    if (!words && rows.length > 1) [["Have all", true], ["Have none", false], ["Clear marks", null]].forEach(([text, value]) => {
      const button = make("button", text);
      button.dataset.key = `${g.kind} ${text}`;
      button.onclick = () => send({marks: Object.fromEntries(g.rows.map(r => [r.id, value]))});
      all.append(button);
    });
    const list = make("ul");
    list.append(...rows.map(r => {
      const row = make("li"), name = make("span", r.name);
      if (r.game) name.append(make("small", "From the game"));
      row.append(name, choice(r.id, r.have, r.name, !r.game));
      return row;
    }));
    const routes = make("div", undefined, "use");
    routes.append(make("span", "Use in routes"), use(g.kind, off(g.kind), g.name));
    box.append(head, make("p", g.about), routes, all, list);
    return [box];
  }));
  if (!$("groups").children.length) $("groups").replaceChildren(make("p", "Nothing found."));
  if (focused) document.querySelector(`#groups [data-key="${CSS.escape(focused)}"]`)?.focus();
}

// The page of the fastest missing teleports route.
window.showTour = t => {
  const focused = document.activeElement?.dataset?.key;
  part("tourkinds", t.kinds, () => {
    $("tourkinds").replaceChildren($("tourkinds").querySelector("legend"), ...t.kinds.map(k => {
      const label = make("label"), box = make("input"), words = make("span");
      box.type = "checkbox";
      box.checked = k.on;
      box.dataset.key = `kind ${k.kind}`;
      box.onchange = () => send({tour: {kind: k.kind, value: box.checked}});
      words.append(make("b", k.name), ` ${k.missing} missing${k.unknown ? `, ${k.unknown} not read from the game yet` : ""}`, make("small", k.how));
      label.append(box, words);
      return label;
    }));
  });
  const chosen = t.kinds.filter(k => k.on), unread = chosen.some(k => k.unknown);
  $("toursum").textContent = !chosen.length ? "Choose at least one kind." : t.busy ? "Planning the route…"
    : t.rows.length ? `${t.rows.length} ${t.rows.length > 1 ? "stops" : "stop"}, about ${t.total} of travel.${t.anywhere ? " Your last place isn't known yet, so this starts at any home point or survival guide. Once you log in, it plans again from where you are." : ""}`
    : t.lost.length || t.skipped.length ? "No stops left with a known way." : unread ? "Nothing known to be missing yet. Change zones once, so the game sends your teleporters." : "You have all of these.";
  $("tourstart").textContent = t.on ? "Stop this route" : "Start";
  $("tourstart").disabled = !t.on && !t.rows.length;
  $("tourstart").onclick = () => { send({tour: {on: !t.on}}); if (!t.on) send({page: ""}); };
  $("touragain").disabled = t.busy || !t.rows.length;
  const line = (r, action, text, message) => {
    const row = make("li"), name = make("span", r.name), button = make("button", text);
    name.append(make("small", r.time ? `${r.kind}, ${r.time}` : r.kind));
    if (r.why) name.append(make("small", r.why));
    button.dataset.key = `${action} ${r.id}`;
    button.setAttribute("aria-label", `${text}: ${r.kind}, ${r.name}`);
    button.onclick = () => send({tour: message});
    row.append(name, button);
    return row;
  };
  part("tourrows", t.rows, () => $("tourrows").replaceChildren(...t.rows.map(r => line(r, "skip", "Skip", {skip: r.id}))));
  part("tourrest", [t.lost, t.skipped], () => {
    const box = (rows, head, note, action, text, message) => {
      if (!rows.length) return [];
      const list = make("ul");
      list.append(...rows.map(r => line(r, action, text, message(r))));
      return [make("h3", `${head} (${rows.length})`), make("p", note), list];
    };
    $("tourrest").replaceChildren(
      ...box(t.lost, "No known way", "The app knows no way there with the teleporters you have. It tries again after each one you claim.", "skip", "Skip", r => ({skip: r.id})),
      ...box(t.skipped, "Skipped", "Not in the route until you put them back.", "unskip", "Put back", r => ({unskip: [r.id]})));
  });
  if (focused) $("tour").querySelector(`[data-key="${CSS.escape(focused)}"]`)?.focus();
};

function drawMap(v) {
  const hasMap = Boolean(v.image);
  $("svg").style.display = hasMap ? "" : "none";
  $("nomap").hidden = hasMap;
  $("nomap").textContent = v.zone ? "No map of this zone." : "The map appears when the game is running.";
  $("tools").hidden = !hasMap;
  $("svg").setAttribute("aria-label", `Map of ${v.zoneName}`);
  if (hasMap && $("img").getAttribute("href") !== v.image) $("img").setAttribute("href", v.image);

  part("floor", [v.zone, v.maps, v.map], () => {
    $("floor").hidden = v.maps < 2;
    $("floor").replaceChildren(...Array.from({length: v.maps}, (_, i) => { const o = make("option", `Map ${i + 1} of ${v.maps}`); o.value = i; return o; }));
    $("floor").value = v.map;
  });

  part("dangers", v.dangers, () => {
    $("dangers").replaceChildren(...v.dangers.map(d => {
      const svg = tag => document.createElementNS("http://www.w3.org/2000/svg", tag);
      const mark = svg(d.nm ? "path" : "circle"), title = svg("title");
      title.textContent = d.nm ? `Notorious Monster: ${d.label}` : d.label;
      mark.setAttribute("class", d.nm ? "nm" : "high");
      if (d.nm) mark.setAttribute("d", "M0-7 7 0 0 7-7 0Z");
      mark.append(title);
      return mark;
    }));
    const nm = v.dangers.some(d => d.nm), high = v.dangers.some(d => !d.nm);
    $("dangerkey").hidden = !nm && !high;
    const [first, second] = $("dangerkey").children;
    first.textContent = nm ? "◆ Notorious Monster" : "";
    second.textContent = high ? "● Above your level" : "";
  });

  // Gathering points seen around you: bright when loaded now, faint when only remembered, and how far you see them.
  part("scan", v.scan, () => $("scan").replaceChildren(...v.scan.map(p => {
    const mark = document.createElementNS("http://www.w3.org/2000/svg", "rect");
    for (const [name, value] of Object.entries({x: -5.5, y: -5.5, width: 11, height: 11})) mark.setAttribute(name, value);
    mark.classList.toggle("gone", !p.live);
    return mark;
  })));

  const show = (id, on) => { $(id).style.display = on ? "" : "none"; };
  show("range", v.range);
  if (v.range) { $("range").setAttribute("cx", v.me.at[0]); $("range").setAttribute("cy", v.me.at[1]); $("range").setAttribute("r", v.range); }
  show("me", v.me); show("goal", v.target); show("tag", v.target); show("box", v.box); show("r1", v.route.length); show("r2", v.route.length);
  if (v.me) {
    // Turn the short way round, and jump instead of glide on a zone change.
    turn += ((v.me.turn - turn) % 360 + 540) % 360 - 180;
    if (zone !== v.zone) jump();
  }
  zone = v.zone;
  if (v.target) $("tagtext").textContent = v.target.label;
  if (v.box) { $("box").setAttribute("x", v.box[0]); $("box").setAttribute("y", v.box[1]); }
  lineUp($("svg"), v.zone, v.image ? v.map : null);
  const line = v.route.length ? "M" + v.route.map(p => p.join(" ")).join("L") : "";
  $("r1").setAttribute("d", line);
  $("r2").setAttribute("d", line);
  $("r2").classList.toggle("guess", v.guess);
  $("etatext").textContent = v.eta;
  zoom(v);
}

// The part of a map in view: the wheel shows a half, a quarter or an eighth, around the point under the mouse, and it can
// frame a way by itself, with parts of more sizes. The same as ingame/vanasuite/lib/zoom.lua, on the map's own
// 512 pixels; x, y is the top left of the part.
function zoomer() {
  const LEVELS = [1, 2, 4, 8];
  const clamp = (value, most) => Math.max(0, Math.min(most, value));
  return {
    key: null, times: 1, x: 0, y: 0, fit: null, held: false, mine: null, panned: false,
    box() { return [this.x, this.y, 512 / this.times, 512 / this.times]; },
    reset() { Object.assign(this, {times: 1, x: 0, y: 0, fit: null, held: false, mine: null, panned: false}); },
    // Before drawing: another map is shown whole.
    on(key) { if (this.key !== key) { this.reset(); this.key = key; } },
    next(closer) { return closer ? LEVELS.find(level => level > this.times) : LEVELS.findLast(level => level < this.times); },
    // A notch in or out, at across, down: where the mouse is on the part in view, from 0 to 1.
    turn(closer, across, down) {
      const times = this.next(closer);
      if (!times) return false;
      this.held = true;       // the wheel goes before framing, until there is another goal
      const old = 512 / this.times, part = 512 / times;
      const from = (corner, at) => clamp(Math.floor((corner + at * old - at * part) / (part / 8) + 0.5) * (part / 8), 512 - part);
      Object.assign(this, {x: from(this.x, across), y: from(this.y, down), times, mine: null, panned: false});
      return true;
    },
    // Dragged: the part's top left corner. It stays there, as after the wheel, and no longer follows you.
    drag(x, y) {
      if (this.times === 1) return false;
      const most = 512 - 512 / this.times;
      Object.assign(this, {x: clamp(x, most), y: clamp(y, most), held: true, panned: true});
      return true;
    },
    // The smallest part that holds all the points, a quarter of the map at the smallest; with close, down to an eighth.
    // It stays while the points are well inside it and it is not much too large.
    frame(goal, points, close) {
      const fresh = this.fit !== goal;
      if (fresh) { this.fit = goal; this.held = false; this.panned = false; }
      if (this.held || !points.length) return;
      const xs = points.map(p => clamp(p[0], 512)), ys = points.map(p => clamp(p[1], 512));
      const left = Math.min(...xs), right = Math.max(...xs), top = Math.min(...ys), bottom = Math.max(...ys);
      const [least, step, margin, edge, slack, corners] = close ? [64, 32, 8, 4, 0, 4] : [128, 64, 32, 8, 64, 2];
      const side = Math.max(least, Math.min(512, Math.ceil((Math.max(right - left, bottom - top) + 2 * margin) / step) * step));
      const now = 512 / this.times;
      const inside = (from, to, corner) => (corner === 0 || from >= corner + edge) && (corner + now >= 512 || to <= corner + now - edge);
      if (!fresh && now >= least && now <= side + slack && inside(left, right, this.x) && inside(top, bottom, this.y)) return;
      const corner = (from, to) => clamp(Math.floor((from + to - side) / 2 / (step / corners) + 0.5) * (step / corners), 512 - side);
      Object.assign(this, {x: corner(left, right), y: corner(top, bottom), times: 512 / side});
    },
    // No more framing: a framed map is shown whole again.
    unframe() { if (this.fit !== null) this.reset(); },
    // Keeps you in the middle half of a zoomed part. A part zoomed to elsewhere stays until you walk into it.
    follow([x, y]) {
      if (this.times === 1 || this.panned) return;
      const part = 512 / this.times;
      this.mine = this.mine || x >= this.x && y >= this.y && x <= this.x + part && y <= this.y + part;
      if (!this.mine) return;
      const corner = (from, at) => at >= from + part / 4 && at <= from + part * 3 / 4 ? from
        : clamp(Math.floor((at - part / 2) / (part / 8) + 0.5) * (part / 8), 512 - part);
      Object.assign(this, {x: corner(this.x, x), y: corner(this.y, y)});
    },
  };
}
const mapZoom = zoomer(), spawnZoom = zoomer();
// The wheel over a map zooms it instead of scrolling the page, until there is nothing more to zoom.
function wheelZoom(svg, view, draw) {
  let turned = 0, last = 0;
  svg.addEventListener("wheel", event => {
    const closer = event.deltaY < 0;
    if (!event.deltaY || !view.next(closer)) return;
    event.preventDefault();
    turned = turned * event.deltaY < 0 ? event.deltaY : turned + event.deltaY * (event.deltaMode ? 40 : 1);
    // A notch of a mouse is one step; a touchpad sends many small ones.
    if (Math.abs(turned) < 40 || event.timeStamp - last < 120) return;
    turned = 0;
    last = event.timeStamp;
    const at = new DOMPoint(event.clientX, event.clientY).matrixTransform(svg.getScreenCTM().inverse()), [x, y, side] = view.box();
    const part = value => Math.max(0, Math.min(1, value / side));
    if (view.turn(closer, part(at.x - x), part(at.y - y))) draw();
  }, {passive: false});
}
// A zoomed map is moved by dragging it.
function dragPan(svg, view, draw) {
  let from = null;
  svg.addEventListener("pointerdown", event => {
    if (event.button || view.times === 1) return;
    event.preventDefault();       // no text is selected on the way
    // a: map pixels for one of the screen's.
    from = {id: event.pointerId, at: [event.clientX, event.clientY], corner: [view.x, view.y], a: svg.getScreenCTM().inverse().a, moved: false};
  });
  svg.addEventListener("pointermove", event => {
    if (from?.id !== event.pointerId) return;
    const dx = event.clientX - from.at[0], dy = event.clientY - from.at[1];
    if (!from.moved && Math.hypot(dx, dy) < 4) return;       // a click that shook
    if (!from.moved) {
      from.moved = true;
      svg.setPointerCapture(event.pointerId);
      svg.classList.add("dragging");
    }
    if (view.drag(from.corner[0] - dx * from.a, from.corner[1] - dy * from.a)) draw();
  });
  const end = () => { from = null; svg.classList.remove("dragging"); };
  for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) svg.addEventListener(type, end);
}
// The square under the mouse, with its name: a zoomed map has its letters and numbers out of view.
function hoverSquare(svg) {
  const rect = svg.querySelector(".hover"), name = svg.querySelector(".hovername");
  const hide = () => { rect.style.display = name.style.display = "none"; };
  const move = event => {
    const matrix = svg.getScreenCTM().inverse(), at = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix);
    const column = Math.floor((at.x - 16) / 32), row = Math.floor((at.y - 16) / 32);
    if (column < 0 || column > 14 || row < 0 || row > 14) return hide();
    const x = 16.5 + 32 * column, y = 16.5 + 32 * row;
    rect.setAttribute("x", x);
    rect.setAttribute("y", y);
    name.textContent = `${String.fromCharCode(65 + column)}-${row + 1}`;
    // matrix.a: map pixels for one of the screen's, so the name keeps its size when zoomed.
    name.setAttribute("transform", `translate(${x + 16} ${y + 16}) scale(${matrix.a})`);
    rect.style.display = name.style.display = "inline";
  };
  svg.addEventListener("pointermove", move);
  svg.addEventListener("pointerleave", hide);
  svg.addEventListener("wheel", event => requestAnimationFrame(() => move(event)), {passive: true});      // after the zoom
}
// The squares you marked and your own marker, on whichever of the two maps shows theirs. size: map pixels in view.
function drawMarks(svg, zone, number, scale) {
  const make = tag => document.createElementNS("http://www.w3.org/2000/svg", tag);
  const marked = view?.squares?.[`${zone}-${number}`] ?? {};
  svg.querySelector(".squares").replaceChildren(...Object.entries(marked).map(([name, colour]) => {
    const rect = make("rect"), [column, row] = name.split("-");
    for (const [key, value] of Object.entries({x: 16.5 + 32 * (column.charCodeAt(0) - 65), y: 16.5 + 32 * (row - 1), width: 32, height: 32}))
      rect.setAttribute(key, value);
    rect.setAttribute("class", `c${colour}`);
    return rect;
  }));
  const marker = view?.marker, pin = svg.querySelector(".marker"), here = marker?.zone === zone && marker?.map === number;
  pin.style.display = here ? "" : "none";
  if (here) pin.setAttribute("transform", `translate(${marker.at.join(" ")}) scale(${scale})`);
}
// A click on a square marks it; a double click puts your marker there, with a route to it. place: the map shown.
function marking(svg, place) {
  let down = null, waiting = 0;
  const at = event => new DOMPoint(event.clientX, event.clientY).matrixTransform(svg.getScreenCTM().inverse());
  const still = event => down && Math.hypot(event.clientX - down[0], event.clientY - down[1]) < 4;     // else a drag
  svg.addEventListener("pointerdown", event => { down = event.button ? null : [event.clientX, event.clientY]; });
  svg.addEventListener("click", event => {
    clearTimeout(waiting);
    const shown = place();
    if (!shown || !still(event) || event.detail > 1) return;
    const {x, y} = at(event), column = Math.floor((x - 16) / 32), row = Math.floor((y - 16) / 32);
    if (column >= 0 && column <= 14 && row >= 0 && row <= 14)
      waiting = setTimeout(() => send({square: [...shown, column, row]}), 350);     // a second click may follow
  });
  svg.addEventListener("dblclick", event => {
    clearTimeout(waiting);
    const shown = place();
    if (!shown || !still(event)) return;
    const {x, y} = at(event);
    send({marker: [...shown, x, y, 18 * svg.getScreenCTM().inverse().a]});     // within 18 pixels of its point is on it
  });
}
marking($("svg"), () => view?.image ? [view.zone, view.map] : null);
marking($("spawnmap"), () => hunt?.map != null ? [hunt.zone, hunt.map] : null);
hoverSquare($("svg"));
hoverSquare($("spawnmap"));
wheelZoom($("svg"), mapZoom, () => { jump(); zoom(view); });
wheelZoom($("spawnmap"), spawnZoom, () => markSpawns());
dragPan($("svg"), mapZoom, () => { jump(); zoom(view); });
dragPan($("spawnmap"), spawnZoom, () => markSpawns());

function zoom(v) {
  mapZoom.on(`${v.zone} ${v.map}`);
  const goal = v.target?.at;
  if (!v.zoomRoute) mapZoom.unframe();
  else {
    const points = [...v.route, ...(v.box ? [v.box, [v.box[0] + 32, v.box[1] + 32]] : [])];
    if (goal) points.push(goal);
    if (!points.length) mapZoom.unframe();
    else mapZoom.frame(goal ? goal.map(Math.round).join(" ") : v.box ? v.box.join(",") : "way", v.me ? [...points, v.me.at] : points, v.zoomClose);
  }
  // With nowhere to go on this map, a zoomed one follows you.
  if (v.me && !goal && !v.box && !v.route.length) mapZoom.follow(v.me.at);
  const box = mapZoom.box();
  $("svg").setAttribute("viewBox", box.join(" "));
  $("fit").textContent = v.zoomRoute || mapZoom.times > 1 ? "Whole map" : "Zoom to route";
  markers(v, box);
  const text = coords(v.me, $("svg"), box);
  $("coords").hidden = !v.image || !text;
  $("coords").textContent = text;
}

// What a zoomed map says in its corner: your square and the squares in view, as "(G-7) · F-H 4-6". A square is in view
// when its middle is. Nothing for the whole map, whose own letters and numbers show.
function coords(me, svg, [left, top, size]) {
  if (size >= 512) return "";
  const letter = i => String.fromCharCode(65 + i), number = i => String(i + 1);
  // The frame isn't always square: it shows more of the map along its longer side.
  const width = svg.clientWidth || 1, height = svg.clientHeight || 1, scale = size / Math.min(width, height);
  const span = (from, side, name) => {
    const extra = (side * scale - size) / 2;
    const first = Math.max(0, Math.ceil((from - extra - 32) / 32)), last = Math.min(14, Math.floor((from + size + extra - 32) / 32));
    return first === last ? name(first) : `${name(first)}-${name(last)}`;
  };
  const seen = `${span(left, width, letter)} ${span(top, height, number)}`;
  const [across, down] = me ? me.at.map(at => Math.floor((at - 16) / 32)) : [-1, -1];
  return across >= 0 && across <= 14 && down >= 0 && down <= 14 ? `(${letter(across)}-${number(down)}) · ${seen}` : seen;
}

// Markers and lines keep their size on screen when the map is zoomed.
function markers(v, [left, top, size]) {
  const side = Math.min($("svg").clientWidth, $("svg").clientHeight) || 480;
  const scale = size / side * 0.95;
  $("svg").style.setProperty("--scale", scale);
  drawMarks($("svg"), v.zone, v.image ? v.map : null, scale);
  if (v.me) $("me").style.transform = `translate(${v.me.at[0]}px,${v.me.at[1]}px) rotate(${turn}deg) scale(${scale})`;
  v.dangers.forEach((d, i) => $("dangers").children[i].setAttribute("transform", `translate(${d.at[0]} ${d.at[1]}) scale(${scale})`));
  v.scan.forEach((p, i) => $("scan").children[i].setAttribute("transform", `translate(${p.at[0]} ${p.at[1]}) scale(${scale})`));
  v.claims.filter(c => c.at).forEach((c, i) => $("spots").children[i].setAttribute("transform", `translate(${c.at[0]} ${c.at[1]}) scale(${scale})`));
  if (!v.target) return;
  // The walking time stands under the name, in the same label, which is then taller.
  const [x, y] = v.target.at, width = Math.max($("tagtext").getComputedTextLength(), $("etatext").getComputedTextLength()) + 10;
  const more = v.eta ? 14 : 0;
  $("tagbox").setAttribute("height", 16 + more);
  $("goal").setAttribute("transform", `translate(${x} ${y}) scale(${scale})`);
  $("tagbox").setAttribute("width", width);
  // Of the places around the goal, take the one that covers the least of the route and of you.
  const w = width * scale, last = left + size - w - 4 * scale;
  const keep = [{at: v.target.at, r: 6, weight: 1000}, ...(v.me ? [{at: v.me.at, r: 9, weight: 100}] : []),
    ...v.route.slice(1).flatMap((to, i) => {
      const from = v.route[i], n = Math.ceil(Math.hypot(to[0] - from[0], to[1] - from[1]) / (4 * scale)) || 1;
      return Array.from({length: n + 1}, (_, k) => ({at: [from[0] + (to[0] - from[0]) * k / n, from[1] + (to[1] - from[1]) * k / n], r: 2, weight: 1}));
    })];
  const [tagX, tagY] = [[10, -12], [-10, -12], [10, 18], [-10, 18], [0, -15], [0, 21], [0, -34], [0, 40]].map(([dx, dy]) => {
    if (dy < 0) dy -= more;
    const beside = dx > 0 ? x + dx * scale : dx < 0 ? x + dx * scale - w : x - w / 2;
    const tx = Math.max(left, Math.min(last, beside)), ty = Math.max(top + 14 * scale, Math.min(top + size - (7 + more) * scale, y + dy * scale));
    const cost = keep.reduce((sum, {at: [px, py], r, weight}) => sum + weight *
      (px > tx - r * scale && px < tx + w + r * scale && py > ty - (11 + r) * scale && py < ty + (5 + more + r) * scale), 0);
    return [tx, ty, cost];
  }).reduce((best, next) => next[2] < best[2] ? next : best);
  $("tag").setAttribute("transform", `translate(${tagX} ${tagY}) scale(${scale})`);
}

function jump() {
  $("me").style.transition = "none";
  requestAnimationFrame(() => requestAnimationFrame(() => { $("me").style.transition = ""; }));
}

window.show = v => {
  view = v;
  $("notice").hidden = !v.notice;
  $("notice").textContent = v.notice || "";
  $("bonus").hidden = !v.bonus;
  write("bonustext", v.bonus || "");
  $("warpring").hidden = !v.warp;
  write("warptext", v.warp || "");
  drawSide();
  $("nationpick").hidden = v.nation == null;
  $("nation").value = v.nation || "";
  drawText(v);
  drawClaims(v);
  drawTravel(v);
  drawMap(v);
  markSpawns();
  markQuests(v.progressed);        // also in what was drawn after the text
  $("goback").hidden = !v.back;
  if (!v.back) scrolled = [];
  if (restore) scrolls().forEach((box, i) => { box.scrollTop = restore[i]; });
  restore = null;
};
$("bonus").lastElementChild.onclick = () => send({bonusSeen: true});
$("warpring").lastElementChild.onclick = () => send({warpSeen: true});
$("resetspeed").onclick = () => send({resetSpeed: true});
$("fit").onclick = () => {
  if (!view) return;
  const on = !view.zoomRoute && mapZoom.times === 1;
  mapZoom.reset();
  view.zoomRoute = on;
  jump();
  zoom(view);
  send({settings: {zoomRoute: on}});
};
$("spawnpicture").onclick = () => $("spawnpicture").classList.toggle("big");
$("spawnpictureimg").onerror = () => { $("spawnpicture").hidden = true; };
$("floor").onchange = event => send({map: Number(event.target.value)});
$("pick").onchange = event => send({quest: event.target.value});
$("undo").onclick = () => send({undo: true});
$("resume").onclick = () => send({rewind: view.peek});
$("readback").onclick = () => send({peek: null});
$("tripback").onclick = () => send({destination: null});
$("menu").onkeydown = event => {
  const next = {ArrowDown: "nextElementSibling", ArrowUp: "previousElementSibling"}[event.key];
  if (next) { event.preventDefault(); document.activeElement[next]?.focus(); }
};
$("goexpansion").onclick = () => {
  const list = $("games"), button = $("goexpansion");
  list.togglePopover();
  if (!list.matches(":popover-open")) return;
  list.style.left = `${button.getBoundingClientRect().right + 10}px`;
  (list.querySelector("[aria-current]") ?? list.firstChild)?.focus();
};
for (const name of ["log", "ports", "upgrades", "guides", "settings", "profile"]) $(`go${name}`).onclick = () => send({page: name});
for (const tab of $("tabs").children) tab.onclick = () => send({page: tab.dataset.page});
$("itemfilter").oninput = drawBags;
for (const id of ["ahserver", "ahlimit", "ahdaily"]) $(id).onchange = () => send({prices: {server: $("ahserver").value, limit: Number($("ahlimit").value) || null, daily: $("ahdaily").checked}});
$("junk").onchange = () => send({junk: $("junk").checked});
$("currenciesall").onchange = drawCurrencies;
$("upgradesall").onchange = drawUpgrades;
for (const place of ["inventory", "storage"]) $(`keep${place}`).onchange = event => send({keep: {[place]: event.target.checked}});
$("style").onchange = event => send({settings: {style: event.target.value}});
$("wording").onchange = event => send({settings: {wording: event.target.value}});
$("nation").onchange = event => send({nation: event.target.value});
$("notify").onchange = event => send({settings: {notify: event.target.checked}});
$("stepicons").onchange = event => send({settings: {stepIcons: event.target.checked}});
$("dangerous").onchange = event => send({settings: {dangers: event.target.checked}});
for (const [id, key] of SETTINGS) $(id).onchange = event => send({settings: {[key]: event.target.checked}});
$("wpm").onchange = event => send({settings: {wpm: event.target.value}});
$("savemaps").onchange = event => send({settings: {saveMaps: event.target.checked}});
$("folder").onclick = () => send({folder: true});
$("report").onclick = () => send({report: true});
$("openingame").onclick = () => send({command: "//vanasuite"});
$("gotour").onclick = $("portstour").onclick = $("triplist").onclick = () => send({page: "tour"});
$("touragain").onclick = () => send({tour: {again: true}});
$("warp").onchange = event => send({marks: {warp: event.target.value || null}});
$("filter").oninput = drawPorts;
window.onresize = () => { if (view) zoom(view); markSpawns(); };
$("spawnclose").onclick = $("spawnwiki").onclick = () => $("spawns").close();
$("spawns").onclick = event => { if (event.target === $("spawns")) $("spawns").close(); };      // a click beside it
$("spawnimg").onerror = () => { $("spawnmap").style.display = "none"; $("spawnnomap").hidden = false; };
$("gofind").onclick = openFind;
$("bartime").onclick = () => $("times").showModal();
$("barjob").onclick = () => send({page: "profile"});
$("barbag").onclick = () => send({page: "inventory"});
$("timesclose").onclick = () => $("times").close();
$("times").onclick = event => { if (event.target === $("times")) $("times").close(); };
$("findtext").oninput = ask;
$("findtext").onkeydown = event => {
  const step = {ArrowDown: 1, ArrowUp: -1}[event.key];
  if (event.isComposing || !step && event.key !== "Enter") return;
  event.preventDefault();
  if (step && rows.length) {
    mark((at + step + rows.length) % rows.length);
    $("findrows").children[at].scrollIntoView({block: "nearest"});
  }
  if (event.key === "Enter") {
    if (shown === $("findtext").value) choose(at);
    else eager = true;
  }
};
$("find").onclick = event => { if (event.target === $("find")) $("find").close(); };
document.addEventListener("keydown", event => {
  const typing = event.target.matches?.("input, select");
  if (event.ctrlKey && event.key.toLowerCase() === "f" || event.key === "/" && !typing && !event.ctrlKey && !event.altKey) {
    event.preventDefault();
    openFind();
  }
});
send({ready: true});
