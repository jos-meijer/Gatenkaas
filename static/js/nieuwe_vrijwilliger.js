import { verstuurFormulier, vrijwilligerUit, wisFouten } from "./utils.js";

export function start() {
  const formulier = document.getElementById("nieuweVrijwilligerForm");
  const modal = document.getElementById("nieuweVrijwilligerModal");
  const teamKeuze = formulier.elements.team;

  modal.addEventListener("show.bs.modal", async () => {
    try {
      const response = await fetch("/api/teams");
      const teams = await response.json();
      const huidigTeam = window.location.pathname.match(/^\/teams\/([^/]+)/)?.[1];
      teamKeuze.replaceChildren(
        ...teams.map((team) => new Option(team.naam.charAt(0).toUpperCase() + team.naam.slice(1), team.naam)),
      );
      if (huidigTeam) {
        teamKeuze.value = decodeURIComponent(huidigTeam);
      }
    } catch {
      teamKeuze.replaceChildren();
    }
  });

  formulier.addEventListener("submit", async (event) => {
    event.preventDefault();
    const vrijwilliger = await verstuurFormulier(formulier, "/api/vrijwilligers", "POST", vrijwilligerUit(formulier));
    if (vrijwilliger) {
      Turbo.visit(`/vrijwilligers/${vrijwilliger.id}`);
    }
  });

  modal.addEventListener("hidden.bs.modal", () => wisFouten(formulier));
}
