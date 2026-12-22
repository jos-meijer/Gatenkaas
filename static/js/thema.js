// Dit script staat in de <head>, zodat de pagina niet eerst in het verkeerde thema verschijnt.
const SLEUTEL = "crewplanner-thema";
const systeemIsDonker = window.matchMedia("(prefers-color-scheme: dark)");

function gekozenThema() {
  try {
    return localStorage.getItem(SLEUTEL);
  } catch {
    return null;
  }
}

function bewaarThema(thema) {
  try {
    localStorage.setItem(SLEUTEL, thema);
  } catch {
    // Zonder opslag geldt de keuze alleen voor deze pagina.
  }
}

function toonThema(thema) {
  document.documentElement.dataset.bsTheme = thema;
}

function themaVanSysteem() {
  return systeemIsDonker.matches ? "dark" : "light";
}

toonThema(gekozenThema() ?? themaVanSysteem());

systeemIsDonker.addEventListener("change", () => {
  if (!gekozenThema()) {
    toonThema(themaVanSysteem());
  }
});

document.addEventListener("click", (event) => {
  if (event.target.closest("#themaknop")) {
    const thema = document.documentElement.dataset.bsTheme === "dark" ? "light" : "dark";
    bewaarThema(thema);
    toonThema(thema);
  }
});
