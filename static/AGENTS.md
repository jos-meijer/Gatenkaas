# Static

`js/` bevat JavaScript zonder framework en zonder build-stap. Het gebruikt Bootstrap uit `layout.html`, en op het rooster canvas-confetti voor als alles vol is.

- Importeer met een gewoon pad, zoals `./utils.js`. De `importmap` in `layout.html` zorgt dat de browser nooit oude en nieuwe bestanden mengt.
- Bewegingen staan in `js/animatie.js`, en staan uit voor wie dat in het systeem heeft ingesteld.
- JavaScript is er voor formulieren, modals, het thema en het inroosteren. Roep alleen de eigen API onder `/api` aan.
- Wie er kan en waarom niet, bepaalt de API. Zet die regels nooit in JavaScript.
- Gebruik `ververs` uit `js/inroosteren.js` na een wijziging. Bouw geen opmaak na in JavaScript.
- Alles wat met slepen kan, kan ook met klikken en met het toetsenbord.
- Verstuur een formulier met `verstuurFormulier` uit `js/utils.js`. Fouten van de API komen dan vanzelf bij het juiste veld.
- Zet tekst op de pagina met `textContent`, nooit met `innerHTML`.
- Eigen opmaak staat in `css/main.css`. Gebruik de kleuren die daar bovenaan staan, zoals `var(--actie)`, en geen losse kleurcodes. Waar elke kleur voor is, staat in `docs/ontwerp.md`.
