// Progressive enhancement only: submission and rule evaluation work without JS.
const city = document.getElementById("municipality");
const state = document.getElementById("state");
const normalize = (text) => text.trim().toLowerCase().replaceAll("-", " ").replace(/\s+/g, " ");
const stateNames = {"new york": "ny", california: "ca", massachusetts: "ma"};

function updateQuestions() {
  const region = stateNames[normalize(state.value)] || normalize(state.value);
  const match = [...document.querySelectorAll("#municipalities option")].find((option) => {
    const names = [option.value, ...option.dataset.aliases.split("|")].map(normalize);
    return names.includes(normalize(city.value)) && normalize(option.dataset.state) === region;
  });
  document.querySelectorAll(".city-questions").forEach((group) => {
    group.hidden = !match || group.dataset.group !== match.dataset.group;
    group.querySelectorAll("input, select").forEach((input) => { input.disabled = group.hidden; });
  });
}
city.addEventListener("input", updateQuestions);
state.addEventListener("input", updateQuestions);
updateQuestions();
