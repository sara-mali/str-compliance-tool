// Evidence links remain ordinary anchors without JS. Enhance links into disclosures.
(() => {
  function revealTarget() {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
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
