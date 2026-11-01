document.addEventListener("click", e => {
  document.querySelectorAll("details.account[open]").forEach(menu => {
    if (!menu.contains(e.target)) menu.removeAttribute("open");
  });
});
document.addEventListener("keydown", e => {
  if (e.key === "Escape") {
    document.querySelectorAll("details.account[open]").forEach(m => m.removeAttribute("open"));
  }
});

document.addEventListener("click", e => {
  const btn = e.target.closest(".pw-toggle");
  if (!btn) return;
  const input = btn.parentElement.querySelector("input");
  const showing = input.type === "text";
  input.type = showing ? "password" : "text";
  btn.setAttribute("aria-label", showing ? "Show password" : "Hide password");
  btn.classList.toggle("on", !showing);
});