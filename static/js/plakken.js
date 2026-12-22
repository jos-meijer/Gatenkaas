import { toonFouten, verstuur, verstuurFormulier, wisFouten } from "./utils.js";

const formulier = document.getElementById("plakForm");
const veld = formulier.elements.tekst;
const knop = formulier.querySelector("[type=submit]");
const resultaat = document.getElementById("plakResultaat");
const sjabloon = document.getElementById("plakRij");
let wachten = null;

function maakLeeg() {
  resultaat.hidden = true;
  knop.disabled = true;
  knop.textContent = "Toevoegen";
}

async function controleer() {
  const tekst = veld.value;
  if (!tekst.trim()) {
    return;
  }
  const { ok, data } = await verstuur("/api/vrijwilligers/plakken/controle", "POST", { tekst });
  if (tekst !== veld.value) {
    return;
  }
  if (ok) {
    toon(data);
  } else {
    toonFouten(formulier, data);
  }
}

function toon({ rijen, aantal_goed: goed }) {
  const fout = rijen.length - goed;
  const overgeslagen = fout ? ` ${fout} ${fout === 1 ? "rij wordt" : "rijen worden"} overgeslagen.` : "";
  resultaat.querySelector("[data-samenvatting]").textContent =
    `${goed} van de ${rijen.length} rijen ${goed === 1 ? "kan" : "kunnen"} erbij.${overgeslagen}`;
  // Wat aandacht vraagt staat bovenaan, ook bij een lange lijst.
  const opVolgorde = [...rijen].sort((een, ander) => (ander.fouten.length > 0) - (een.fouten.length > 0));
  resultaat.querySelector("tbody").replaceChildren(...opVolgorde.map(maakRij));
  resultaat.hidden = false;
  knop.disabled = !goed;
  knop.textContent = goed ? `${goed} toevoegen` : "Toevoegen";
}

function maakRij({ naam, email, fouten }) {
  const rij = sjabloon.content.cloneNode(true);
  rij.querySelector("[data-naam]").textContent = naam || "Geen naam";
  rij.querySelector("[data-email]").textContent = email;
  rij.querySelector("[data-uitkomst]").textContent = fouten.join(" ") || "Goed";
  rij.querySelector("tr").classList.toggle("vraagt-aandacht", fouten.length > 0);
  return rij;
}

veld.addEventListener("input", () => {
  maakLeeg();
  wisFouten(formulier);
  clearTimeout(wachten);
  wachten = setTimeout(controleer, 300);
});

formulier.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!knop.disabled && (await verstuurFormulier(formulier, "/api/vrijwilligers/plakken", "POST", { tekst: veld.value }))) {
    window.location.reload();
  }
});

formulier.closest(".modal").addEventListener("shown.bs.modal", () => veld.focus());
formulier.closest(".modal").addEventListener("hidden.bs.modal", () => {
  veld.value = "";
  maakLeeg();
  wisFouten(formulier);
});
