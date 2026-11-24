for (const link of document.querySelectorAll(".nav a")) {
  const path = new URL(link.href).pathname;
  const current = window.location.pathname;
  if (current === path || (path !== "/" && current.startsWith(path))) {
    link.setAttribute("aria-current", "page");
  }
}
