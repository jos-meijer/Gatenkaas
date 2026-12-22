import { confetti, laatVliegen } from "./animatie.js";
import { verstuur, verstuurFormulier, vrijwilligerUit } from "./utils.js";

let melding = null;
// Een dienst en een vrijwilliger openen vanaf het overzicht en het rooster in hetzelfde venster in het midden.
let venster = null;
let ongedaan = null;

export function start() {
  melding = document.getElementById("melding");
  venster = maakVenster();
  ongedaan = null;
  venster?.element.addEventListener("show.bs.modal", neemMeldingMee);
  venster?.element.addEventListener("hidden.bs.modal", ruimVensterOp);
}

function maakVenster() {
  const element = document.getElementById("venster");
  return element && {
    element,
    inhoud: element.querySelector("[data-inhoud]"),
    terug: element.querySelector("[data-terug]"),
    bediening: new bootstrap.Modal(element),
    url: null,
    vorige: [],
    geopendVanaf: null,
  };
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
  const { href } = window.location;
  const nieuw = await haalPagina(href);
  if (href !== window.location.href) {
    return;
  }
  for (const deel of document.querySelectorAll("[data-ververs]")) {
    const nieuwDeel = nieuw.querySelector(`[data-ververs="${deel.dataset.ververs}"]`);
    if (nieuwDeel) {
      const { scrollTop } = deel;
      deel.replaceWith(nieuwDeel);
      nieuwDeel.scrollTop = scrollTop;
    }
  }
  if (venster?.url) {
    await vul(venster.url);
  }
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
  const binnen = venster?.url ? venster.inhoud : document;
  const zelfde = focus && [...binnen.querySelectorAll(`[data-focus="${focus}"]`)].find((deel) => deel.checkVisibility());
  (zelfde || binnen.querySelector("h1"))?.focus({ preventScroll: true });
}

async function vul(url) {
  const { element } = venster;
  const pagina = await haalPagina(url);
  if (!element.isConnected) {
    return;
  }
  venster.inhoud.replaceChildren(pagina.querySelector("[data-vensterinhoud]"));
  venster.element.setAttribute("aria-label", titel());
}

function titel() {
  return venster.inhoud.querySelector("h1").textContent;
}

async function open(url) {
  const vorige = venster.url && { url: venster.url, titel: titel() };
  if (await toon(url)) {
    venster.vorige.push(...(vorige ? [vorige] : []));
    toonTerug();
  }
}

async function gaTerug() {
  if (await toon(venster.vorige.at(-1).url)) {
    venster.vorige.pop();
    toonTerug();
  }
}

async function toon(url) {
  const { element } = venster;
  try {
    await vul(url);
  } catch {
    if (element.isConnected) {
      window.location.href = url;
    }
    return false;
  }
  if (!element.isConnected) {
    return false;
  }
  venster.url = url;
  venster.bediening.show();
  venster.element.scrollTop = 0;
  venster.inhoud.querySelector("h1").focus({ preventScroll: true });
  return true;
}

function toonTerug() {
  const vorige = venster.vorige.at(-1);
  venster.terug.hidden = !vorige;
  venster.terug.querySelector("span").textContent = vorige?.titel ?? "";
}

export function sluitVenster() {
  venster?.bediening.hide();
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
  } else if (knop?.matches("[data-terug]")) {
    gaTerug();
  }

  const link = event.target.closest("a[data-venster]");
  const nieuwTabblad = event.ctrlKey || event.metaKey || event.shiftKey;
  if (link && venster && !nieuwTabblad) {
    event.preventDefault();
    venster.geopendVanaf ??= link.dataset.focus;
    open(link.href);
  }
});

document.addEventListener("submit", async (event) => {
  const formulier = event.target;
  if (!formulier.dataset.wijzigen) {
    return;
  }
  event.preventDefault();
  // De knop gaat tijdens het opslaan uit. Zo blijft het toetsenbord in het venster, en werkt Escape gewoon.
  formulier.closest(".modal")?.focus();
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

// Een open venster houdt het toetsenbord vast. De melding gaat daarom mee, anders is Ongedaan maken niet te bereiken.
function neemMeldingMee() {
  venster.element.append(melding);
}

function ruimVensterOp() {
  const { geopendVanaf } = venster;
  Object.assign(venster, { url: null, vorige: [], geopendVanaf: null });
  venster.inhoud.replaceChildren();
  toonTerug();
  document.body.append(melding);
  zetFocusTerug(geopendVanaf);
}
