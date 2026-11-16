// Evidence links are ordinary anchors. With JS, opening a link to a finding inside a
// collapsed <details> section expands that section first so the jump lands on visible text.
(() => {
  function revealTarget() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (!target) return;
    let parent = target.parentElement;
    while (parent) {
      if (parent.tagName === "DETAILS") parent.open = true;
      parent = parent.parentElement;
    }
    target.scrollIntoView({block: "nearest"});
  }
  window.addEventListener("hashchange", revealTarget);
  if (location.hash) revealTarget();
})();
