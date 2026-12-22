import * as inroosteren from "./inroosteren.js";
import * as nieuweVrijwilliger from "./nieuwe_vrijwilliger.js";
import * as rooster from "./rooster.js";
import * as teams from "./teams.js";
import * as uploaden from "./uploaden.js";
import * as vrijwilligerVerwijderen from "./vrijwilliger_verwijderen.js";
import * as vrijwilligers from "./vrijwilligers.js";

const onderdelen = [inroosteren, nieuweVrijwilliger, rooster, teams, uploaden, vrijwilligerVerwijderen, vrijwilligers];
let eerstePagina = true;

// Turbo wisselt alleen de inhoud van de pagina. Dit script draait dus één keer, en elke nieuwe pagina begint hier.
document.addEventListener("turbo:load", () => {
  for (const onderdeel of onderdelen) {
    onderdeel.start();
  }
  if (!eerstePagina) {
    // Zo merkt een schermlezer dat er een andere pagina staat.
    document.getElementById("inhoud").focus({ preventScroll: true });
  }
  eerstePagina = false;
});

// Een open venster houdt het toetsenbord vast, ook als de pagina eronder al weg is.
document.addEventListener("turbo:before-render", () => {
  for (const venster of document.querySelectorAll(".modal.show")) {
    bootstrap.Modal.getInstance(venster)?.dispose();
  }
});

// Een foutpagina laadt de browser zelf, want Turbo zou daar alle scripts nog een keer starten.
document.addEventListener("turbo:before-fetch-response", (event) => {
  const { fetchResponse } = event.detail;
  if (event.target === document.documentElement && !fetchResponse.succeeded) {
    event.preventDefault();
    window.location.href = fetchResponse.location.href;
  }
});

// Een dienst of vrijwilliger die in het venster opent, hoeft Turbo niet alvast op te halen.
document.addEventListener("turbo:before-prefetch", (event) => {
  if (event.target.matches("[data-venster]") && document.getElementById("venster")) {
    event.preventDefault();
  }
});
