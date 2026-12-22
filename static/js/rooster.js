import { meld, roosterAllenIn, roosterIn, sluitMelding, sluitVenster } from "./inroosteren.js";

const KAN = "Kan ingedeeld worden";
const WEERGAVE = "gatenkaas-weergave";
let keuze = null;
let zoeken = null;
let voorstelbalk = null;
let rooster = null;
let gekozen = null;
let voorstel = [];

export function start() {
  keuze = document.getElementById("keuze");
  zoeken = document.getElementById("zoeken");
  voorstelbalk = document.getElementById("voorstelbalk");
  rooster = document.getElementById("rooster");
  gekozen = null;
  voorstel = [];
  if (rooster) {
    zoeken.addEventListener("input", zoek);
    toonWeergave(localStorage.getItem(WEERGAVE) === "tijdlijn" ? "tijdlijn" : "dagen");
  }
}

async function kies(knop) {
  const { mens: id, naam } = knop.dataset;
  stopVoorstel();
  sluitMelding();
  gekozen = { id, naam, beoordelingen: [] };
  sluitVenster();
  await toonKeuze();
}

function stop() {
  gekozen = null;
  toonKeuze();
}

async function toonKeuze() {
  const huidig = gekozen;
  if (huidig) {
    const response = await fetch(`/api/vrijwilligers/${huidig.id}/diensten`);
    huidig.beoordelingen = response.ok ? await response.json() : [];
    if (gekozen !== huidig) {
      return;
    }
  }
  keuze.hidden = !gekozen;
  keuze.querySelector("[data-keuzenaam]").textContent = gekozen?.naam ?? "";
  for (const knop of document.querySelectorAll("[data-mens]")) {
    const isGekozen = knop.dataset.mens === gekozen?.id;
    knop.setAttribute("aria-pressed", isGekozen);
    knop.closest(".mens").classList.toggle("gekozen", isGekozen);
  }
  for (const dienst of document.querySelectorAll("[data-dienst]")) {
    toonBeoordeling(dienst);
  }
}

function toonBeoordeling(dienst) {
  const beoordeling = gekozen?.beoordelingen.find(({ dienst_id }) => dienst_id === dienst.dataset.dienst);
  const kan = beoordeling?.uitkomst === KAN;
  dienst.classList.toggle("kan-wel", Boolean(beoordeling) && kan);
  dienst.classList.toggle("kan-niet", Boolean(beoordeling) && !kan);
  const reden = dienst.querySelector(".dienst-reden");
  if (reden) {
    reden.hidden = !beoordeling || kan;
    reden.textContent = beoordeling?.reden ?? "";
  }
  for (const plek of dienst.querySelectorAll("[data-plektekst]")) {
    plek.textContent = kan ? `Zet ${gekozen.naam.split(" ")[0]} hier` : "Vrije plek";
  }
}

async function vraagVoorstel() {
  stop();
  sluitVenster();
  sluitMelding();
  const pagina = rooster;
  const response = await fetch("/api/diensten/voorstel").catch(() => null);
  if (pagina !== rooster) {
    return;
  }
  if (!response?.ok) {
    meld("Het voorstel kon niet worden gemaakt. Probeer het opnieuw.");
    return;
  }
  voorstel = await response.json();
  if (!voorstel.length) {
    meld("Er is niemand meer die op een vrije plek kan.");
    return;
  }
  toonVoorstel();
}

function toonVoorstel() {
  for (const dienst of document.querySelectorAll("[data-dienst]")) {
    const namen = voorstel.filter(({ dienst_id }) => dienst_id === dienst.dataset.dienst);
    const plekken = dienst.querySelectorAll("[data-plek]");
    namen.forEach(({ vrijwilliger }, nummer) => {
      const plek = plekken[nummer];
      plek.classList.add("voorgesteld");
      plek.querySelector("[data-plektekst]").textContent = dienst.matches(".blok") ? vrijwilliger.split(" ")[0] : vrijwilliger;
    });
  }
  const over = Number(document.querySelector("[data-vrij]").dataset.vrij) - voorstel.length;
  const rest = over ? ` ${over} ${over === 1 ? "plek blijft" : "plekken blijven"} leeg.` : "";
  voorstelbalk.querySelector("[data-voorsteltekst]").textContent =
    `Voorstel voor ${voorstel.length} ${voorstel.length === 1 ? "plek" : "plekken"}. Er is nog niets opgeslagen.${rest}`;
  voorstelbalk.hidden = false;
  voorstelbalk.querySelector("[data-overnemen]").focus({ preventScroll: true });
}

function stopVoorstel() {
  if (!voorstel.length) {
    return;
  }
  voorstel = [];
  voorstelbalk.hidden = true;
  for (const plek of document.querySelectorAll(".voorgesteld")) {
    plek.classList.remove("voorgesteld");
    plek.querySelector("[data-plektekst]").textContent = "Vrije plek";
  }
}

async function neemOver() {
  const paren = voorstel.map(({ dienst_id, vrijwilliger_id }) => ({ dienst: dienst_id, vrijwilliger: vrijwilliger_id }));
  voorstel = [];
  voorstelbalk.hidden = true;
  await roosterAllenIn(paren);
}

function toonWeergave(weergave) {
  rooster.dataset.toon = weergave;
  for (const knop of document.querySelectorAll("[data-weergave]")) {
    knop.setAttribute("aria-pressed", knop.dataset.weergave === weergave);
  }
}

async function zetGekozenOp(dienst) {
  const { id } = gekozen;
  stop();
  await roosterIn(dienst.dataset.dienst, id);
}

function zoek() {
  const tekst = zoeken.value.trim().toLowerCase();
  for (const mens of document.querySelectorAll("[data-zoektekst]")) {
    mens.classList.toggle("d-none", !mens.dataset.zoektekst.includes(tekst));
  }
}

// Met capture gaat dit voor de klik in inroosteren.js, die anders het venster opent.
document.addEventListener(
  "click",
  (event) => {
    const mens = event.target.closest("[data-mens]");
    const plek = event.target.closest("[data-plek]");
    if (mens) {
      if (mens.dataset.mens === gekozen?.id) {
        stop();
      } else {
        kies(mens);
      }
    } else if (event.target.closest("[data-voorstel]")) {
      vraagVoorstel();
    } else if (event.target.closest("[data-overnemen]")) {
      neemOver();
    } else if (event.target.closest("[data-annuleren]")) {
      stopVoorstel();
    } else if (event.target.closest("[data-weergave]")) {
      const { weergave } = event.target.closest("[data-weergave]").dataset;
      toonWeergave(weergave);
      localStorage.setItem(WEERGAVE, weergave);
    } else if (event.target.closest("[data-stoppen]")) {
      stop();
    } else if (plek && gekozen) {
      event.preventDefault();
      event.stopPropagation();
      zetGekozenOp(plek.closest("[data-dienst]"));
    } else if (event.target.closest("a[data-venster], [data-afhalen]")) {
      stopVoorstel();
      if (gekozen) {
        stop();
      }
    }
  },
  { capture: true },
);

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    stopVoorstel();
    if (gekozen) {
      stop();
    }
  }
});

document.addEventListener("dragstart", (event) => {
  const mens = event.target.closest?.("[data-mens]");
  if (mens) {
    event.dataTransfer.setData("text/plain", mens.dataset.naam);
    event.dataTransfer.effectAllowed = "move";
    kies(mens);
  }
});

function markeer(dienst) {
  for (const ander of document.querySelectorAll(".sleep-boven")) {
    ander.classList.toggle("sleep-boven", ander === dienst);
  }
  dienst?.classList.add("sleep-boven");
}

document.addEventListener("dragover", (event) => {
  const dienst = event.target.closest?.("[data-dienst]");
  markeer(gekozen ? dienst : null);
  if (gekozen && dienst) {
    event.preventDefault();
  }
});

document.addEventListener("drop", (event) => {
  const dienst = event.target.closest?.("[data-dienst]");
  if (gekozen && dienst) {
    event.preventDefault();
    zetGekozenOp(dienst);
  }
});

document.addEventListener("dragend", () => {
  markeer(null);
  if (gekozen) {
    stop();
  }
});

document.addEventListener("ververst", () => {
  if (rooster) {
    zoek();
  }
  if (gekozen) {
    toonKeuze();
  }
});
