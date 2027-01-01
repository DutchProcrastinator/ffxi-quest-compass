"use strict";
// Windows only (questcompass/win.py): makes the page talk to the app the way app.js expects, and adds what GTK does outside the page.
(() => {
  const waiting = [];
  let api = null;
  const post = text => api ? api.post(text) : waiting.push(text);
  const say = message => post(JSON.stringify(message));
  window.webkit = {messageHandlers: {compass: {postMessage: post}}};
  window.addEventListener("pywebviewready", () => {
    api = window.pywebview.api;
    waiting.splice(0).forEach(text => api.post(text));
  });
  window.qcErrors = [];
  window.addEventListener("error", event => window.qcErrors.push(String(event.message)));
  say({hello: true});

  // A copy needs the click itself here, so the page does it.
  window.qcCopy = text => navigator.clipboard.writeText(text).then(() => window.toast("Copied"));

  window.toast = (text, sticky) => {
    let box = document.getElementById("toasts");
    if (!box) {
      box = document.body.appendChild(document.createElement("div"));
      box.id = "toasts";
      box.setAttribute("role", "status");
    }
    const note = box.appendChild(document.createElement("button"));
    note.textContent = text;
    note.title = "Close";
    note.onclick = () => note.remove();
    if (!sticky) setTimeout(() => note.remove(), 5000);
  };

  // Links out of the app open in the browser, not in this window.
  document.addEventListener("click", event => {
    const link = event.target.closest?.("a[href]");
    if (event.defaultPrevented || !link || !/^https?:/.test(link.getAttribute("href"))) return;
    event.preventDefault();
    say({open: link.getAttribute("href")});
  });
  document.addEventListener("contextmenu", event => {
    if (!event.target.matches?.("input")) event.preventDefault();
  });

  document.addEventListener("DOMContentLoaded", () => {
    const settings = document.getElementById("folder");
    if (!settings) return;
    const label = document.createElement("label");
    label.className = "check";
    const box = label.appendChild(document.createElement("input"));
    box.type = "checkbox";
    box.id = "ontop";
    label.append("Keep this window above others");
    box.onchange = () => say({top: box.checked});
    settings.before(label);
  });
  window.showOnTop = on => { const box = document.getElementById("ontop"); if (box) box.checked = on; };

  // The first start, on setup.html.
  const screen = (title, text) => {
    const main = document.getElementById("setup");
    main.replaceChildren();
    for (const [tag, content] of [["h1", title], ["p", text]]) main.appendChild(document.createElement(tag)).textContent = content;
    return main;
  };
  const button = (parent, text, action) => {
    const made = parent.appendChild(document.createElement("button"));
    made.textContent = text;
    made.onclick = action;
    return made;
  };
  const row = (parent, title, text, label, action) => {
    const box = parent.appendChild(document.createElement("div"));
    box.className = "found";
    const words = box.appendChild(document.createElement("div"));
    words.appendChild(document.createElement("b")).textContent = title;
    words.appendChild(document.createElement("code")).textContent = text;
    button(box, label, action);
  };
  window.showSetup = data => {
    const main = screen("Where is the game?", data.text);
    for (const found of data.found) row(main, "Found Windower", found, "Use", () => say({use: found}));
    button(main, "Choose folder…", () => say({folder: true}));
  };
  window.showLoading = command => {
    const main = screen("The add-on is in Windower", "It tells Quest Compass where you are. It sends nothing to the game unless you switch that on in Settings.");
    for (const [title, text] of [["Now: type this in the game", "//" + command],
      ["At every start: add this line at the end of Windower's scripts\\init.txt", command]])
      row(main, title, text, "Copy", () => navigator.clipboard.writeText(text).then(() => window.toast("Copied")));
    button(main, "Continue", () => say({screen: "guide"}));
  };
})();
