// Progressive enhancement: type-ahead suggestions; "Find my city" still works without JS.
(() => {
  const field = document.querySelector(".address-field");
  const input = document.getElementById("address");
  const list = document.getElementById("address-suggestions");
  const panel = document.getElementById("address-panel");
  const status = document.getElementById("address-status");
  if (!field || !input || !list || !panel) return;
  let suggestions = [];
  let active = -1;
  let timer = null;
  let controller = null;

  function close() {
    panel.hidden = true;
    list.replaceChildren();
    input.setAttribute("aria-expanded", "false");
    input.removeAttribute("aria-activedescendant");
    active = -1;
  }

  function highlight(index) {
    active = index;
    [...list.children].forEach((item, i) => item.setAttribute("aria-selected", String(i === index)));
    if (index >= 0) input.setAttribute("aria-activedescendant", list.children[index].id);
    else input.removeAttribute("aria-activedescendant");
  }

  function render() {
    list.replaceChildren(...suggestions.map((suggestion, index) => {
      const item = document.createElement("li");
      item.id = `address-option-${index}`;
      item.setAttribute("role", "option");
      item.setAttribute("aria-selected", "false");
      const label = document.createElement("span");
      label.textContent = suggestion.label;
      const meta = document.createElement("small");
      meta.textContent = `${suggestion.municipality}, ${suggestion.state}${suggestion.supported ? " · Supported" : " · Not yet supported"}`;
      if (suggestion.supported) meta.className = "supported";
      item.append(label, meta);
      // mousedown fires before the input loses focus.
      item.addEventListener("mousedown", event => { event.preventDefault(); choose(suggestion); });
      return item;
    }));
    panel.hidden = suggestions.length === 0;
    input.setAttribute("aria-expanded", String(!panel.hidden));
    status.textContent = suggestions.length ? `${suggestions.length} address suggestions available.` : "";
  }

  async function lookup(query) {
    controller?.abort();
    controller = new AbortController();
    try {
      const response = await fetch(field.dataset.suggestUrl, {
        method: "POST", body: new URLSearchParams({ q: query }), signal: controller.signal,
        headers: { Accept: "application/json" },
      });
      if (!response.ok) return;
      const data = await response.json();
      if (input.value.trim() !== query) return;
      suggestions = Array.isArray(data.suggestions) ? data.suggestions : [];
      active = -1;
      render();
    } catch (error) {
      if (error.name !== "AbortError") close();
    }
  }

  function choose(suggestion) {
    input.value = suggestion.label;
    close();
    const questionnaire = document.getElementById("questionnaire");
    const city = document.getElementById("municipality");
    const state = document.getElementById("state");
    if (questionnaire && city && state) {
      city.value = suggestion.municipality;
      state.value = suggestion.state;
      city.dispatchEvent(new Event("input", { bubbles: true }));
      document.dispatchEvent(new CustomEvent("str:located", { detail: suggestion }));
      return;
    }
    // Landing page: send only city and state onward, never the address.
    const form = document.createElement("form");
    form.method = "post";
    form.action = field.dataset.checkUrl;
    for (const [name, value] of Object.entries({ municipality: suggestion.municipality, state: suggestion.state, located: "yes" })) {
      const hidden = document.createElement("input");
      hidden.type = "hidden"; hidden.name = name; hidden.value = value;
      form.append(hidden);
    }
    document.body.append(form);
    form.submit();
  }

  input.addEventListener("input", () => {
    clearTimeout(timer);
    const query = input.value.trim();
    if (query.length < 4) { controller?.abort(); suggestions = []; close(); return; }
    timer = setTimeout(() => lookup(query), 250);
  });
  input.addEventListener("keydown", event => {
    if (panel.hidden || !suggestions.length) return;
    if (event.key === "ArrowDown") { event.preventDefault(); highlight((active + 1) % suggestions.length); }
    else if (event.key === "ArrowUp") { event.preventDefault(); highlight((active - 1 + suggestions.length) % suggestions.length); }
    else if (event.key === "Enter" && active >= 0) { event.preventDefault(); choose(suggestions[active]); }
    else if (event.key === "Escape") { event.preventDefault(); close(); }
  });
  input.addEventListener("blur", () => setTimeout(close, 100));
})();
