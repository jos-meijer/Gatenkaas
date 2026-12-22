import { toonFouten, verstuur, verstuurFormulier, wisFouten } from "./utils.js";

export function start() {
  const formulier = document.getElementById("uploadForm");
  if (!formulier) {
    return;
  }
  const veld = formulier.elements.bestand;
  const knop = formulier.querySelector("[type=submit]");
  const resultaat = document.getElementById("uploadResultaat");
  const sjabloon = document.getElementById("uploadRij");
  let gekozen = null;

  function maakLeeg() {
    gekozen = null;
    veld.value = "";
    resultaat.hidden = true;
    knop.disabled = true;
    knop.textContent = "Toevoegen";
    wisFouten(formulier);
  }

  async function leesBestand(bestand) {
    // De inhoud wordt nu bewaard. Wat de planner straks toevoegt, is dan precies wat er gecontroleerd is.
    const gegevens = new FormData();
    gegevens.append("bestand", new Blob([await bestand.arrayBuffer()]), bestand.name);
    return gegevens;
  }

  async function controleer() {
    const [bestand] = veld.files;
    if (!bestand) {
      return;
    }
    let gegevens;
    try {
      gegevens = await leesBestand(bestand);
    } catch {
      toonFouten(formulier, { detail: [{ loc: ["bestand"], msg: "Dit bestand kan niet worden geopend. Sluit het eerst in Excel." }] });
      return;
    }
    const { ok, data } = await verstuur("/api/vrijwilligers/uploaden/controle", "POST", gegevens);
    if (bestand !== veld.files[0]) {
      return;
    }
    if (ok) {
      gekozen = gegevens;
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

  // Zonder leegmaken merkt de browser het niet als je hetzelfde bestand verbetert en opnieuw kiest.
  veld.addEventListener("click", maakLeeg);
  veld.addEventListener("change", controleer);

  formulier.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (gekozen && !knop.disabled && (await verstuurFormulier(formulier, "/api/vrijwilligers/uploaden", "POST", gekozen))) {
      Turbo.visit(window.location.href, { action: "replace" });
    }
  });

  formulier.closest(".modal").addEventListener("shown.bs.modal", () => veld.focus());
  formulier.closest(".modal").addEventListener("hidden.bs.modal", maakLeeg);
}
