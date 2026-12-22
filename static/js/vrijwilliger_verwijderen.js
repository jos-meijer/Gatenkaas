import { verstuurFormulier, wisFouten } from "./utils.js";

export function start() {
  const formulier = document.getElementById("vrijwilligerVerwijderenForm");
  if (!formulier) {
    return;
  }
  formulier.addEventListener("submit", async (event) => {
    event.preventDefault();
    const url = `/api/vrijwilligers/${formulier.dataset.vrijwilliger}`;
    if (await verstuurFormulier(formulier, url, "DELETE")) {
      Turbo.visit("/vrijwilligers");
    }
  });

  formulier.closest(".modal").addEventListener("hidden.bs.modal", () => wisFouten(formulier));
}
