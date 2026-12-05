// TallyBridge front end (fictional demo). Remediated version: first-sprint fixes applied.

function renderCarrierNote(container, note) {
  // FIXED: text, not HTML
  const p = document.createElement("p");
  p.textContent = note;
  container.replaceChildren(p);
}

function renderCarrierName(el, name) {
  el.textContent = name;
}

function parseReply(text) {
  return JSON.parse(text);
}

function banner(msg) {
  // NOT FIXED in this sprint: raw document.write
  document.write("<div class='banner'>" + msg + "</div>");
}
