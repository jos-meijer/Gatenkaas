import { verstuurFormulier, wisFouten } from "./utils.js";

export function start() {
  const nieuwTeam = document.getElementById("nieuwTeamForm");
  if (!nieuwTeam) {
    return;
  }
  const teamWijzigen = document.getElementById("teamWijzigenForm");
  const teamVerwijderen = document.getElementById("teamVerwijderenForm");

  nieuwTeam.addEventListener("submit", async (event) => {
    event.preventDefault();
    const team = await verstuurFormulier(nieuwTeam, "/api/teams", "POST", {
      naam: new FormData(nieuwTeam).get("naam"),
    });
    if (team) {
      Turbo.visit(`/teams/${encodeURIComponent(team.naam)}`);
    }
  });

  teamWijzigen?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const url = `/api/teams/${encodeURIComponent(teamWijzigen.dataset.team)}`;
    const team = await verstuurFormulier(teamWijzigen, url, "PUT", {
      naam: new FormData(teamWijzigen).get("naam"),
    });
    if (team) {
      Turbo.visit(`/teams/${encodeURIComponent(team.naam)}`);
    }
  });

  teamVerwijderen?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const url = `/api/teams/${encodeURIComponent(teamVerwijderen.dataset.team)}`;
    if (await verstuurFormulier(teamVerwijderen, url, "DELETE")) {
      Turbo.visit("/teams");
    }
  });

  for (const formulier of [nieuwTeam, teamWijzigen, teamVerwijderen]) {
    formulier?.closest(".modal").addEventListener("hidden.bs.modal", () => wisFouten(formulier));
  }
}
