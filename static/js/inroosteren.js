import { confetti, laatVliegen } from "./animatie.js";
import { verstuur, verstuurFormulier, vrijwilligerUit } from "./utils.js";

const melding = document.getElementById("melding");
// Een dienst opent links in het paneel, met het rooster ernaast. Een vrijwilliger opent in een venster in het midden.
const paneel = maakVenster("paneel", bootstrap.Offcanvas);
const venster = maakVenster("venster", bootstrap.Modal);
const vensters = [venster, paneel].filter(Boolean);
let ongedaan = null;

function maakVenster(id, Soort) {
  const element = document.getElementById(id);
  return element && { element, inhoud: element.querySelector("[data-inhoud]"), bediening: new Soort(element), url: null };
}

async function haalPagina(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`${url} gaf ${response.status}`);
  }
  return new DOMParser().parseFromString(await response.text(), "text/html");
}

// Haalt de pagina opnieuw op en vervangt alleen de delen met data-ververs. Zo staat de opmaak op één plek: in templates/.
export async function ververs() {
  const focus = document.activeElement?.dataset.focus;
  const ingevuld = nietOpgeslagen();
  const nieuw = await haalPagina(window.location.href);
  for (const deel of document.querySelectorAll("[data-ververs]")) {
    const nieuwDeel = nieuw.querySelector(`[data-ververs="${deel.dataset.ververs}"]`);
    if (nieuwDeel) {
      const { scrollTop } = deel;
      deel.replaceWith(nieuwDeel);
      nieuwDeel.scrollTop = scrollTop;
    }
  }
  await Promise.all(vensters.filter(({ url }) => url).map((deel) => vul(deel, deel.url)));
  zetTerug(ingevuld);
  document.dispatchEvent(new Event("ververst"));
  zetFocusTerug(focus);
}

// Wie midden in het wijzigen iemand inroostert, houdt wat er al is ingevuld.
function nietOpgeslagen() {
  const formulier = document.querySelector("[data-wijzigen][data-gewijzigd]");
  return formulier && { id: formulier.dataset.wijzigen, velden: [...new FormData(formulier)] };
}

function zetTerug(ingevuld) {
  const formulier = ingevuld && document.querySelector(`[data-wijzigen="${ingevuld.id}"]`);
  if (formulier) {
    for (const [naam, waarde] of ingevuld.velden) {
      formulier.elements[naam].value = waarde;
    }
    formulier.dataset.gewijzigd = "true";
  }
}

function zetFocusTerug(focus) {
  if (document.activeElement !== document.body) {
    return;
  }
  const zelfde = focus && [...document.querySelectorAll(`[data-focus="${focus}"]`)].find((deel) => deel.checkVisibility());
  (zelfde || (vensters.find(({ url }) => url)?.inhoud ?? document).querySelector("h1"))?.focus({ preventScroll: true });
}

async function vul(deel, url) {
  const pagina = await haalPagina(url);
  deel.inhoud.replaceChildren(pagina.querySelector("[data-paneelinhoud]"));
}

async function open(deel, url) {
  try {
    await vul(deel, url);
  } catch {
    window.location.href = url;
    return;
  }
  deel.url = url;
  deel.inhoud.scrollTop = 0;
  if (deel === paneel) {
    venster.bediening.hide();
  }
  deel.bediening.show();
  deel.inhoud.querySelector("h1").focus({ preventScroll: true });
}

export function sluitPaneel() {
  for (const { bediening } of vensters) {
    bediening.hide();
  }
}

export function meld(tekst, ongedaanMaken = null) {
  ongedaan = ongedaanMaken;
  melding.querySelector("[data-meldingtekst]").textContent = tekst;
  melding.querySelector("[data-ongedaan]").classList.toggle("d-none", !ongedaan);
  melding.classList.remove("d-none");
}

export function sluitMelding() {
  melding.classList.add("d-none");
}

function foutTekst(data) {
  return typeof data.detail === "string" ? data.detail : "Er ging iets mis. Probeer het opnieuw.";
}

export async function roosterIn(dienst, vrijwilliger) {
  const { ok, data } = await verstuur(`/api/diensten/${dienst}/inroosteringen`, "POST", {
    vrijwilliger_id: Number(vrijwilliger),
  });
  if (!ok) {
    meld(foutTekst(data));
    return;
  }
  const tekst = `${data.vrijwilliger} is van ${data.dienst} gehaald.`;
  meld(`${data.vrijwilliger} staat op ${data.dienst}.`, () => haalAf(dienst, vrijwilliger, tekst));
  await laatVliegen([{ dienst, vrijwilliger }]);
  await ververs();
  vierAlsVol();
}

function vierAlsVol() {
  if (document.querySelector("[data-vrij]")?.dataset.vrij === "0") {
    confetti();
  }
}

// Meer mensen tegelijk, met één knop om alles terug te draaien.
export async function roosterAllenIn(paren) {
  const gelukt = [];
  for (const paar of paren) {
    const { ok } = await verstuur(`/api/diensten/${paar.dienst}/inroosteringen`, "POST", {
      vrijwilliger_id: Number(paar.vrijwilliger),
    });
    if (ok) {
      gelukt.push(paar);
    }
  }
  const mislukt = paren.length - gelukt.length;
  const rest = mislukt ? ` Bij ${mislukt} lukte het niet.` : "";
  meld(`${gelukt.length} ${gelukt.length === 1 ? "plek" : "plekken"} gevuld.${rest}`, gelukt.length ? () => haalAllenAf(gelukt) : null);
  await laatVliegen(gelukt);
  await ververs();
  vierAlsVol();
}

async function haalAllenAf(paren) {
  let gelukt = 0;
  for (const { dienst, vrijwilliger } of paren) {
    const { ok } = await verstuur(`/api/diensten/${dienst}/inroosteringen/${vrijwilliger}`, "DELETE");
    gelukt += ok ? 1 : 0;
  }
  const rest = gelukt < paren.length ? ` Bij ${paren.length - gelukt} lukte het niet.` : "";
  meld(`${gelukt} ${gelukt === 1 ? "plek is" : "plekken zijn"} weer vrij.${rest}`);
  await ververs();
}

async function kopieer(knop) {
  const { kopieer: tekst, kopieermelding } = knop.dataset;
  try {
    await navigator.clipboard.writeText(tekst);
    meld(kopieermelding);
  } catch {
    meld("Kopiëren lukt niet in deze browser.");
  }
}

async function haalAf(dienst, vrijwilliger, tekst) {
  const { ok, data } = await verstuur(`/api/diensten/${dienst}/inroosteringen/${vrijwilliger}`, "DELETE");
  if (!ok) {
    meld(foutTekst(data));
    return;
  }
  meld(tekst, () => roosterIn(dienst, vrijwilliger));
  await ververs();
}

document.addEventListener("click", (event) => {
  const knop = event.target.closest("button");
  if (knop?.dataset.inroosteren) {
    roosterIn(knop.dataset.inroosteren, knop.dataset.vrijwilliger);
  } else if (knop?.dataset.afhalen) {
    haalAf(knop.dataset.afhalen, knop.dataset.vrijwilliger, knop.dataset.melding);
  } else if (knop?.matches("[data-ongedaan]")) {
    sluitMelding();
    ongedaan?.();
  } else if (knop?.matches("[data-meldingdicht]")) {
    sluitMelding();
  }

  if (knop?.dataset.kopieer) {
    kopieer(knop);
  }

  const link = event.target.closest("a[data-paneel], a[data-venster]");
  const doel = link?.matches("[data-venster]") ? venster : paneel;
  const nieuwTabblad = event.ctrlKey || event.metaKey || event.shiftKey;
  if (link && doel && !nieuwTabblad) {
    event.preventDefault();
    open(doel, link.href);
  }
});

document.addEventListener("submit", async (event) => {
  const formulier = event.target;
  if (!formulier.dataset.wijzigen) {
    return;
  }
  event.preventDefault();
  const bevestigd = formulier.dataset.bevestigd === "true";
  const url = `/api/vrijwilligers/${formulier.dataset.wijzigen}?bevestigd=${bevestigd}`;
  const vrijwilliger = await verstuurFormulier(formulier, url, "PUT", vrijwilligerUit(formulier));
  if (vrijwilliger) {
    meld(`De gegevens van ${vrijwilliger.naam} zijn opgeslagen.`);
    delete formulier.dataset.gewijzigd;
    await ververs();
    bevestigOpKnop(vrijwilliger.id);
  }
});

function bevestigOpKnop(id) {
  const knop = document.querySelector(`[data-wijzigen="${id}"] [type=submit]`);
  if (knop) {
    knop.textContent = "Opgeslagen ✓";
    setTimeout(() => {
      knop.textContent = "Opslaan";
    }, 2500);
  }
}

// Een bevestiging geldt alleen voor wat er op dat moment is ingevuld.
document.addEventListener("input", (event) => {
  const formulier = event.target.closest("[data-wijzigen]");
  if (formulier) {
    delete formulier.dataset.bevestigd;
    formulier.dataset.gewijzigd = "true";
    formulier.querySelector("[type=submit]").textContent = "Opslaan";
  }
});

for (const deel of vensters) {
  for (const soort of ["hidden.bs.offcanvas", "hidden.bs.modal"]) {
    deel.element.addEventListener(soort, () => {
      deel.url = null;
      deel.inhoud.replaceChildren();
    });
  }
}
