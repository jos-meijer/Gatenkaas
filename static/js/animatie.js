const rustig = window.matchMedia("(prefers-reduced-motion: reduce)");

function zichtbaar(selector) {
  return [...document.querySelectorAll(selector)].find((deel) => deel.checkVisibility());
}

// Laat elke vrijwilliger van de lijst naar de vrije plek vliegen. Zo zie je waar iemand terechtkomt.
export async function laatVliegen(paren) {
  if (rustig.matches) {
    return;
  }
  const gebruikt = new Set();
  await Promise.all(
    paren.map(({ dienst, vrijwilliger }, nummer) => {
      const van =
        zichtbaar(`[data-mens="${vrijwilliger}"]`) ??
        zichtbaar(`[data-inroosteren="${dienst}"][data-vrijwilliger="${vrijwilliger}"]`);
      const naar = [...document.querySelectorAll(`[data-dienst="${dienst}"] [data-plek]`)].find(
        (plek) => plek.checkVisibility() && !gebruikt.has(plek),
      );
      if (!van || !naar) {
        return null;
      }
      gebruikt.add(naar);
      return vlieg(van, naar, voornaam(vrijwilliger), nummer * 70);
    }),
  );
}

function voornaam(vrijwilliger) {
  return document.querySelector(`[data-mens="${vrijwilliger}"]`)?.dataset.naam.split(" ")[0] ?? "";
}

async function vlieg(van, naar, naam, wacht) {
  const begin = van.getBoundingClientRect();
  const einde = naar.getBoundingClientRect();
  const kloon = document.createElement("span");
  kloon.className = "vliegt";
  kloon.setAttribute("aria-hidden", "true");
  kloon.textContent = naam;
  kloon.style.left = `${begin.left}px`;
  kloon.style.top = `${begin.top}px`;
  document.body.append(kloon);
  const x = einde.left - begin.left;
  const y = einde.top - begin.top;
  await kloon
    .animate(
      [
        { transform: "none", opacity: 1 },
        { transform: `translate(${x / 2}px, ${y / 2 - 50}px) scale(1.15)`, offset: 0.5 },
        { transform: `translate(${x}px, ${y}px)`, opacity: 1 },
      ],
      { duration: 480, delay: wacht, easing: "ease-in-out", fill: "both" },
    )
    .finished.catch(() => {});
  kloon.remove();
}

export function confetti() {
  if (!rustig.matches) {
    window.confetti?.({ particleCount: 160, spread: 100, origin: { y: 0.35 }, disableForReducedMotion: true });
  }
}
