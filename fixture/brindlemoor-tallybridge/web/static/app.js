// TallyBridge front end (fictional demo, deliberately flawed)

function renderCarrierNote(container, note) {
  // FLAW: untrusted text written as HTML
  container.innerHTML = "<p>" + note + "</p>";
}

function renderCarrierName(el, name) {
  // SAFE LOOKALIKE: textContent
  el.textContent = name;
}

function runFormula(formula) {
  // FLAW: eval on a string from the page
  return eval(formula);
}

function parseReply(text) {
  // SAFE LOOKALIKE: JSON.parse
  return JSON.parse(text);
}

function banner(msg) {
  // FLAW: raw document.write
  document.write("<div class='banner'>" + msg + "</div>");
}
