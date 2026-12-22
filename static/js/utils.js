export async function verstuur(url, method, gegevens) {
  try {
    const isBestand = gegevens instanceof FormData;
    const response = await fetch(url, {
      method,
      headers: isBestand ? {} : { "Content-Type": "application/json" },
      body: isBestand ? gegevens : JSON.stringify(gegevens),
    });
    return { ok: response.ok, data: await response.json().catch(() => ({})) };
  } catch {
    return { ok: false, data: { detail: "Er is geen verbinding met de server. Probeer het opnieuw." } };
  }
}

export async function verstuurFormulier(formulier, url, method, gegevens) {
  wisFouten(formulier);
  // Een half ingevulde datum is voor de browser leeg. Zonder deze controle zou de datum ongemerkt verdwijnen.
  const half = [...formulier.elements].filter((veld) => veld.validity?.badInput);
  if (half.length) {
    toonFouten(formulier, {
      detail: half.map((veld) => ({ loc: [veld.name], msg: "Vul de hele datum in: dag, maand en jaar." })),
    });
    return null;
  }
  const knop = formulier.querySelector("[type=submit]");
  knop.disabled = true;
  const { ok, data } = await verstuur(url, method, gegevens);
  knop.disabled = false;
  if (ok) {
    return data;
  }
  toonFouten(formulier, data);
  return null;
}

export function vrijwilligerUit(formulier) {
  const gegevens = Object.fromEntries(new FormData(formulier));
  return { ...gegevens, geboortedatum: gegevens.geboortedatum || null };
}

export function wisFouten(formulier) {
  formulier.querySelectorAll(".is-invalid").forEach(wisVeldfout);
  const algemeen = formulier.querySelector("[data-formulierfout]");
  algemeen.textContent = "";
  algemeen.classList.add("d-none");
  algemeen.classList.replace("alert-warning", "alert-danger");
}

export function toonFouten(formulier, fout) {
  if (fout.detail?.bevestigen) {
    formulier.dataset.bevestigd = "true";
    formulier.querySelector("[type=submit]").textContent = "Toch opslaan";
    toonAlgemeneFout(formulier, fout.detail.melding);
    formulier.querySelector("[data-formulierfout]").classList.replace("alert-danger", "alert-warning");
    return;
  }
  if (!Array.isArray(fout.detail)) {
    toonAlgemeneFout(formulier, typeof fout.detail === "string" ? fout.detail : "Er ging iets mis. Probeer het opnieuw.");
    return;
  }
  const overig = [];
  for (const { loc, msg } of fout.detail) {
    const veld = formulier.elements[loc.at(-1)];
    const melding = veld?.parentElement.querySelector(".invalid-feedback");
    if (melding) {
      veld.classList.add("is-invalid");
      veld.setAttribute("aria-invalid", "true");
      melding.textContent = msg;
      // Zo leest een schermlezer de fout voor bij het veld waar hij over gaat.
      melding.id ||= `${veld.id}-fout`;
      veld.dataset.uitleg ??= veld.getAttribute("aria-describedby") ?? "";
      veld.setAttribute("aria-describedby", `${melding.id} ${veld.dataset.uitleg}`.trim());
      veld.addEventListener("input", () => wisVeldfout(veld), { once: true });
    } else {
      overig.push(msg);
    }
  }
  if (overig.length) {
    toonAlgemeneFout(formulier, overig.join(" "));
  }
  formulier.querySelector(".is-invalid")?.focus();
}

function wisVeldfout(veld) {
  veld.classList.remove("is-invalid");
  veld.removeAttribute("aria-invalid");
  if (veld.dataset.uitleg) {
    veld.setAttribute("aria-describedby", veld.dataset.uitleg);
  } else {
    veld.removeAttribute("aria-describedby");
  }
}

function toonAlgemeneFout(formulier, tekst) {
  const algemeen = formulier.querySelector("[data-formulierfout]");
  algemeen.textContent = tekst;
  algemeen.classList.remove("d-none");
}
