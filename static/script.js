let panzoomInstance;

function clearHighlight() {
  for (var elem of document.querySelectorAll(".highlighted")) {
    elem.classList.remove("highlighted");
  }
}

function getGraphComponent(child) {
  let target = child;
  while (!target.classList.contains("node") && !target.classList.contains("flowchart-link")) {
    target = target.parentNode;
  }
  return target;
}

  document.addEventListener("DOMContentLoaded", () => {
  panzoomInstance = panzoom(
    document.querySelector("svg#big-graph>g"),
    {
      zoomDoubleClickSpeed: 1,
      bounds: true,
      boundsPadding: 0.1,
    }
  );
  for (var elem of document.querySelectorAll(".node, .flowchart-link")) {
    let link = elem.querySelector('a');
    if (link !== null) {
      elem.dataset['href'] = link.href;
      link.outerHTML = link.innerHTML; // yeet
    }
    elem.addEventListener("click", (e) => {
      var target = getGraphComponent(e.target);
      if (target.dataset.hasOwnProperty('href')) {
      document.querySelector("#sidebar").classList.remove("hidden");
        window.location = target.dataset['href'];
      }
    });
  }
  document.querySelector("svg").addEventListener("dblclick", (e) => {
    clearHighlight();
  });
  window.addEventListener("hashchange", () => {
    if (window.location.hash.startsWith("#node-")) {
      clearHighlight();
      let target = getGraphComponent(document.querySelector(window.location.hash.replace('#node-', '#graphnode-')));
      target.classList.add("highlighted");
      // panzoomInstance.centerOn(target);

      var parent = target.ownerSVGElement;
      if (!parent) {
        throw new Error('target element is required to be within the scene');
      }
      let clientRect = target.getBoundingClientRect();
      let cx = clientRect.left + clientRect.width / 2;
      let cy = clientRect.top + clientRect.height / 2;
      let sidebar = document.querySelector("#sidebar");
      let sidebarWidth = sidebar.classList.contains("hidden") ? 0 : sidebar.getBoundingClientRect().width;
      let container = parent.getBoundingClientRect();
      let dx = (container.width - sidebarWidth) / 2 - cx;
      let dy = container.height / 2 - cy;
      panzoomInstance.moveBy(dx, dy, true);
    }
  });
  document.querySelector("#sidebar-showhide").addEventListener("click", () => {
    document.querySelector("#sidebar").classList.toggle("hidden");
  });
});
