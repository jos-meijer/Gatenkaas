export function start() {
  const zoeken = document.getElementById("zoekVrijwilliger");
  if (!zoeken) {
    return;
  }
  const team = document.getElementById("kiesTeam");
  const rijen = [...document.querySelectorAll("tr[data-naam]")];

  function filter() {
    const tekst = zoeken.value.trim().toLowerCase();
    for (const rij of rijen) {
      rij.hidden = !rij.dataset.naam.includes(tekst) || Boolean(team.value && rij.dataset.team !== team.value);
    }
    document.getElementById("nietsGevonden").hidden = rijen.some((rij) => !rij.hidden);
  }

  zoeken.addEventListener("input", filter);
  team.addEventListener("change", filter);
}
