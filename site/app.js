"use strict";
const menu = document.querySelector(".mobile");
const sidebar = document.querySelector(".sidebar");
menu?.addEventListener("click", () => {
  const open = sidebar.classList.toggle("open");
  menu.setAttribute("aria-expanded", String(open));
});
for (const pre of document.querySelectorAll("pre")) {
  const button = document.createElement("button");
  button.className = "copy"; button.type = "button"; button.textContent = "Copy";
  button.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(pre.querySelector("code")?.textContent || ""); button.textContent = "Copied"; }
    catch { button.textContent = "Select code to copy"; }
    setTimeout(() => button.textContent = "Copy", 1600);
  });
  pre.prepend(button);
}
const input = document.querySelector("#search");
const results = document.querySelector("#results");
let index = [];
const base = document.documentElement.dataset.root;
fetch(base + "search.json").then(r => { if(!r.ok) throw Error(); return r.json(); }).then(data => { index = data; }).catch(() => {});
input?.addEventListener("input", () => {
  const q = input.value.trim().toLowerCase();
  results.replaceChildren();
  if (!q) return;
  const terms = q.split(/\s+/);
  const matches = index.map(x => ({...x, score: terms.every(t => (x.title + " " + x.text).toLowerCase().includes(t)) ? (x.title.toLowerCase().includes(q) ? 2 : 1) : 0})).filter(x => x.score).sort((a,b) => b.score-a.score).slice(0,9);
  for (const item of matches) {
    const a = document.createElement("a");
    a.href = base + item.path; a.textContent = item.title;
    const small = document.createElement("small"); small.textContent = item.group; a.append(small); results.append(a);
  }
  if (!matches.length) { const p = document.createElement("p"); p.textContent = "No matching documentation."; results.append(p); }
});
input?.addEventListener("keydown", e => { if(e.key==="Escape") { input.value="";results.replaceChildren(); } if(e.key==="Enter") results.querySelector("a")?.click(); });
document.addEventListener("click", e => { if(!e.target.closest(".search")) results.replaceChildren(); });
