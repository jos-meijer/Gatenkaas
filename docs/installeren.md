# Installeren

Je hebt Git en uv nodig. uv installeert ook Python, dus dat hoef je niet apart te doen. OpenCode heb je al geïnstalleerd in les 1. Volg hieronder de stappen voor je eigen besturingssysteem.

## Windows

Werk in Ubuntu (WSL), net als in les 1. Open Ubuntu via het Startmenu en volg de stappen bij [Linux en WSL](#linux-en-wsl). Zet het project in je Ubuntu-thuismap (`cd ~`) en niet ergens onder `/mnt/c/`. Daar is alles veel trager, en ziet de app wijzigingen soms niet.

Werk je zonder WSL, met de desktop-app van OpenCode, open dan PowerShell en typ deze twee commando's.

```powershell
winget install --id Git.Git -e
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Sluit PowerShell daarna en open een nieuwe. Ga dan verder bij [Het project ophalen en starten](#het-project-ophalen-en-starten). De commando's daar werken ook in PowerShell.

## macOS

Open Terminal met Cmd + spatie en typ "Terminal". Typ daarna deze twee commando's.

```bash
xcode-select --install
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Het eerste commando installeert Git. Krijg je een venster, kies dan "Installeren" en wacht tot het klaar is. Meldt het commando dat Git al geïnstalleerd is, dan is dat ook goed. Sluit daarna de Terminal en open een nieuwe.

## Linux en WSL

Typ deze commando's in de terminal. Het laatste commando laadt de terminal opnieuw, zodat uv gevonden wordt.

```bash
sudo apt update
sudo apt install -y git curl unzip
curl -LsSf https://astral.sh/uv/install.sh | sh
exec $SHELL
```

Gebruik je geen Ubuntu of Debian, installeer Git dan met de pakketbeheerder van je distributie.

## Controleren of alles werkt

Met deze twee commando's zie je of Git en uv goed zijn geïnstalleerd.

```bash
git --version
uv --version
```

Zie je bij allebei een versienummer, dan ben je klaar. Heb je Git nog nooit gebruikt, vertel Git dan wie je bent. Anders kun je straks niet committen.

```bash
git config --global user.name "Jouw Naam"
git config --global user.email "jij@voorbeeld.nl"
```

## Het project ophalen en starten

Wil je je eigen versie op GitHub bewaren, klik dan op https://github.com/jos-meijer/Gatenkaas op **Use this template**. Gebruik daarna bij `git clone` het adres van je eigen repo.

Deze commando's halen het project op, maken de database met nepdata en starten de app. Dit werkt op elk systeem, ook in PowerShell.

```bash
git clone https://github.com/jos-meijer/Gatenkaas.git
cd Gatenkaas
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run python populate_db.py
uv run fastapi dev main.py
```

Open daarna http://127.0.0.1:8000. Op http://127.0.0.1:8000/docs zie en probeer je de API. Als alles goed gaat, zie je het overzicht. Klik je op Rooster, dan zie je deze pagina.

![Het rooster van Gatenkaas met de diensten per dag](startpagina.png)

Laat de terminal met `fastapi dev` open terwijl je werkt, en start de agent in een tweede terminal in dezelfde map. De app laadt zichzelf opnieuw na elke wijziging. Na elke prompt ververs je dus de pagina en zie je wat er veranderd is. De agent draait na elke wijziging zelf de tests, controleert of de app nog werkt en geeft je een link naar de pagina om te bekijken. Die afspraken staan in `AGENTS.md`.

## De browsertests aanzetten

Dit hoeft niet, maar is handig als je iets verandert aan het klikken of slepen. Zes tests doen in een echte browser wat een planner doet. Zonder testbrowser worden ze overgeslagen, en werkt de rest gewoon.

```bash
uv run playwright install --only-shell chromium
```

Dit doe je één keer. Daarna draaien ze mee met `uv run pytest`. Je hebt er internet bij nodig. Mist er op Linux of WSL iets, draai dan `uv run playwright install-deps chromium`.

## De link voor vrijwilligers overal laten werken

Met "Genereer link" stuur je een vrijwilliger het eigen rooster. Zonder deze stappen werkt die link alleen op je eigen computer. Je zet één lege pagina online met GitHub Pages. Het rooster zelf zit in de link.

1. Zet je eigen versie van het project op GitHub, in een openbare repo.
2. Ga op GitHub naar Settings en dan Pages. Kies bij Source voor "Deploy from a branch", en daaronder `main` en `/docs`. Klik op Save.
3. Zet in `.env` waar de pagina staat, met je eigen naam en repo. Let op de hoofdletters en de schuine streep aan het eind.

```
LINK_ADRES=https://jouw-naam.github.io/jouw-repo/mijn-diensten/
```

4. Stop de app en start hem opnieuw. Na een paar minuten staat de pagina online en werkt een nieuwe link overal.

GitHub Pages zet de hele map `docs` online. Zet daar dus niets in wat niet iedereen mag zien.

## Als git clone niet lukt

Je kunt het project ook als zip downloaden. Ga naar https://github.com/jos-meijer/Gatenkaas, kies Code en daarna Download ZIP. Pak de zip daarna zo uit:

- WSL: `cd ~` en daarna `unzip /mnt/c/Users/<jouw-naam>/Downloads/Gatenkaas-main.zip`
- macOS: dubbelklik op de zip in Downloads, en typ daarna `cd ~/Downloads`
- Windows zonder WSL: klik met de rechtermuisknop op de zip, kies "Alles uitpakken" en ga daarna in PowerShell met `cd` naar de uitgepakte map

Zet daarna zelf Git op het project, anders kun je straks niets terugdraaien.

```bash
cd Gatenkaas-main
git init
git add -A
git commit -m "Start"
```

Ga dan verder met `uv sync` uit de stappen hierboven.

## Problemen bij het installeren

In deze tabel staan de problemen die het vaakst voorkomen, met wat je dan doet.

| Je ziet                                                  | Doe dit                                                                                                                              |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `uv` of `git` wordt niet herkend, of `command not found` | Sluit de terminal en open een nieuwe. Helpt dat niet, doe dan de installatiestap voor je systeem opnieuw                             |
| `Please tell me who you are` bij een commit              | Doe de twee `git config`-regels bij [Controleren of alles werkt](#controleren-of-alles-werkt)                                        |
| `address already in use` bij `fastapi dev`               | Er draait al een app. Sluit die terminal, of start met `uv run fastapi dev main.py --port 8001` en open http://127.0.0.1:8001        |
| `no such table` op een pagina                            | Draai `uv run alembic upgrade head` en ververs de pagina                                                                             |
| De pagina verandert niet na een wijziging                | Kijk of de terminal met `fastapi dev` nog draait. Werk je in WSL, controleer dan of het project in `~` staat en niet onder `/mnt/c/` |
| Een andere foutmelding                                   | Plak de foutmelding in OpenCode en vraag wat er mis is                                                                               |

## Als het misgaat

Met deze commando's zet je de wijzigingen van de agent terug.

```bash
git status
git restore .
git clean -fd
```

`git status` laat zien wat er veranderd is. `git restore .` zet gewijzigde bestanden terug naar de laatste commit. `git clean -fd` haalt nieuwe bestanden weg die de agent heeft gemaakt. Wat je zo weggooit, is definitief weg. Met `git clean -n` zie je eerst wat er zou verdwijnen.

Je kunt de agent ook vragen om alles terug te zetten naar de laatste commit. Lees dan wel eerst wat hij gaat doen.

`uv run python populate_db.py` zet het rooster en de nepvrijwilligers terug. Wat je zelf hebt toegevoegd, blijft staan.

Is de database in de war, gooi dan `crewplanner.db` weg en draai `uv run alembic upgrade head` en `uv run python populate_db.py` opnieuw.
