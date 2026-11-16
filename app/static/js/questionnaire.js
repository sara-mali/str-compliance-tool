// Progressive enhancement: every section and city refresh works without JS.
(() => {
  const form = document.getElementById("questionnaire");
  if (!form) return;
  const city = document.getElementById("municipality");
  const state = document.getElementById("state");
  const normalize = text => text.trim().toLowerCase().replaceAll("-", " ").replace(/\s+/g, " ");
  const stateNames = Object.fromEntries([...document.querySelectorAll("#states option[data-name]")].map(option => [option.dataset.name, option.value.toLowerCase()]));
  const questions = [...form.querySelectorAll(".question")];
  const steps = [...form.querySelectorAll(".form-step")];
  const indicators = [...form.querySelectorAll(".step-progress li")];
  const back = document.getElementById("step-back");
  const next = document.getElementById("step-next");
  const submit = document.getElementById("assess-submit");
  const progress = document.getElementById("form-progress");
  let step = Math.min(Number(form.dataset.startStep) || 0, steps.length - 1);
  let showAll = false;
  const allQuestions = document.getElementById("show-all-questions");

  // "Step 2 of 4 · 3 of 7 questions answered" for the visible questions only.
  function updateProgress() {
    const active = questions.filter(question => !question.hidden);
    const answered = active.filter(question => Boolean(question.querySelector("select, input[type=number]")?.value)).length;
    progress.textContent = `${showAll ? "All 4 sections" : `Step ${step + 1} of ${steps.length}`} · ${answered} of ${active.length} questions answered. Blank answers are fine.`;
  }

  // Show the shared questions plus the selected city's questions whose conditions are met.
  // Hidden inputs are disabled so they are never submitted.
  function updateQuestions() {
    const region = stateNames[normalize(state.value)] || normalize(state.value);
    const match = [...document.querySelectorAll("#municipalities option")].find(option => {
      const names = [option.value, ...(option.dataset.aliases || "").split("|")].map(normalize);
      return names.includes(normalize(city.value)) && normalize(option.dataset.state) === region;
    });
    const names = match ? new Set(JSON.parse(match.dataset.fields)) : null;
    const conditions = match ? JSON.parse(match.dataset.conditions || "{}") : {};
    // A conditional question shows only when every answer it depends on matches.
    const valueOf = name => form.elements[name]?.value || "";
    const applies = name => (conditions[name] || []).every(([field, allowed]) => allowed.includes(valueOf(field)));
    // Place each conditional question right after the question it depends on, so it appears where the user is.
    Object.entries(conditions).forEach(([name, conds]) => {
      const dependent = form.querySelector(`.question[data-field="${name}"]`);
      const control = form.querySelector(`.question[data-field="${conds[conds.length - 1][0]}"]`);
      if (dependent && control && dependent.parentElement === control.parentElement
          && control.compareDocumentPosition(dependent) & Node.DOCUMENT_POSITION_PRECEDING) {
        control.after(dependent);
      }
    });
    questions.forEach(question => {
      const name = question.dataset.field;
      question.hidden = names ? !(names.has(name) && applies(name)) : question.dataset.group !== "common";
      question.querySelectorAll("input, select").forEach(input => { input.disabled = question.hidden; });
    });
    updateProgress();
  }

  // One section at a time (unless "Skip to all questions"); focus moves to the new heading.
  function showStep(focus = false) {
    steps.forEach((section, index) => { section.hidden = !showAll && index !== step; });
    indicators.forEach((indicator, index) => {
      if (!showAll && index === step) indicator.setAttribute("aria-current", "step");
      else indicator.removeAttribute("aria-current");
    });
    back.hidden = showAll || step === 0;
    next.hidden = showAll || step === steps.length - 1;
    submit.hidden = !next.hidden;
    updateProgress();
    if (focus) steps[step].querySelector("legend").focus();
  }

  allQuestions.hidden = false;
  allQuestions.addEventListener("click", () => {
    showAll = !showAll;
    allQuestions.textContent = showAll ? "Use step-by-step questions" : "Skip to all questions";
    showStep();
  });
  back.addEventListener("click", () => { step = Math.max(0, step - 1); showStep(true); });
  next.addEventListener("click", () => { step = Math.min(steps.length - 1, step + 1); showStep(true); });
  // Enter advances the step rather than accidentally submitting an unfinished form.
  form.addEventListener("submit", event => {
    if (!showAll && step < steps.length - 1 && !event.submitter?.classList.contains("city-refresh")) {
      event.preventDefault(); step += 1; showStep(true);
    }
  });
  // A picked address suggestion fills city/state; skip ahead only for supported cities.
  document.addEventListener("str:located", event => {
    const { municipality, state: region, supported } = event.detail;
    const message = document.getElementById("location-message");
    message.textContent = supported
      ? `City found: ${municipality}, ${region}. Confirm the city and state; address lookup does not verify property eligibility.`
      : `${municipality}, ${region} is not yet supported. No verified rule profile is available for this city.`;
    message.hidden = false;
    updateQuestions();
    if (supported && !showAll) { step = 1; showStep(true); }
  });
  form.addEventListener("input", updateQuestions);
  form.addEventListener("change", updateQuestions);
  window.addEventListener("pageshow", updateQuestions);
  form.querySelector(".city-refresh").hidden = true;
  updateQuestions();
  showStep();
})();
