document.addEventListener("DOMContentLoaded", () => {
  const svg = document.querySelector("svg#big-graph");
  const sidebar = document.querySelector("#sidebar");
  const sidebarToggle = document.querySelector("#sidebar-showhide");
  const panzoomInstance = panzoom(svg.querySelector(":scope > g"), {
    zoomDoubleClickSpeed: 1,
    bounds: true,
    boundsPadding: 0.1,
    onTouch: (e) => {
      return false;
    },
  });

  function setSidebarExpanded(expanded) {
    sidebar.classList.toggle("hidden", !expanded);
    sidebar.inert = !expanded;
    sidebarToggle.setAttribute("aria-expanded", String(expanded));
    sidebarToggle.textContent = expanded ? "Hide sidebar" : "Show sidebar";
  }

  function clearHighlight() {
    for (const node of svg.querySelectorAll(".highlighted")) {
      node.classList.remove("highlighted");
    }
  }

  function syncFragment() {
    clearHighlight();
    let id;
    try {
      id = decodeURIComponent(window.location.hash.slice(1));
    } catch {
      return;
    }
    if (id === "") {
      return;
    }
    const article = document.getElementById(id);
    if (!article?.matches("#nodes > article, #pubs > article")) {
      return;
    }

    setSidebarExpanded(true);
    article.tabIndex = -1;
    article.focus({ preventScroll: true });
    sidebar.scrollTop += article.getBoundingClientRect().top - sidebar.getBoundingClientRect().top;

    if (!id.startsWith("node-")) {
      return;
    }
    const node = document.getElementById(`graph${id}`)?.closest(".node");
    if (!node) {
      return;
    }
    node.classList.add("highlighted");
    requestAnimationFrame(() => {
      if (!node.classList.contains("highlighted")) {
        return;
      }
      const target = node.getBoundingClientRect();
      const container = svg.getBoundingClientRect();
      const dx = container.left + (container.width - sidebar.getBoundingClientRect().width) / 2
        - (target.left + target.width / 2);
      const dy = container.top + container.height / 2 - (target.top + target.height / 2);
      panzoomInstance.moveBy(dx, dy, true);
    });
  }

  for (const node of svg.querySelectorAll(".node")) {
    const link = node.querySelector("a");
    if (!link) {
      continue;
    }
    const hash = link.hash;
    link.outerHTML = link.innerHTML;
    node.addEventListener("click", (event) => {
      event.preventDefault();
      if (window.location.hash === hash) {
        syncFragment();
      } else {
        setSidebarExpanded(true);
        window.location.hash = hash;
      }
    });
  }

  svg.addEventListener("dblclick", clearHighlight);
  sidebarToggle.addEventListener("click", () => {
    setSidebarExpanded(sidebar.inert);
  });
  window.addEventListener("hashchange", syncFragment);
  syncFragment();
});
