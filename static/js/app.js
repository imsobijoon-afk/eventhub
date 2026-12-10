document.addEventListener("submit", (e) => {
  const msg = e.target.dataset.confirm;
  if (msg && !confirm(msg)) e.preventDefault();
});

document.querySelectorAll("table.stack").forEach((table) => {
  const heads = [...table.querySelectorAll("thead th")].map((th) => th.textContent.trim());
  table.querySelectorAll("tbody tr").forEach((tr) =>
    [...tr.children].forEach((td, i) => heads[i] && td.setAttribute("data-label", heads[i]))
  );
});

document.querySelectorAll(".nav nav a").forEach((link) =>
  link.addEventListener("click", () => {
    const toggle = document.getElementById("nav-toggle");
    if (toggle) toggle.checked = false;
  })
);

setTimeout(() => document.querySelectorAll(".alert.success").forEach((el) => el.remove()), 6000);

document.addEventListener("click", (e) => {
  document.querySelectorAll(".pop-wrap[open]").forEach((d) => {
    if (!d.contains(e.target)) d.removeAttribute("open");
  });
});
