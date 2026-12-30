# GTA VI – kompletný checklist

Jeden súbor, ~3 000 položiek po jednej: misie, Strangers & Freaks, bunkre, trezory so safe kódmi, collectibles, stunty, preteky, aktivity, stat boosty, easter eggy, vozidlá, zbrane, zvieratá.

- Live: https://littlesmithsro.github.io/gta6-checklist/
- Otvori v prehliadači, odklikávaj — progres sa ukladá len v tvojom prehliadači (localStorage).

## Zdroje dát
PowerPyx (100 % checklist, walkthrough), MapGenie (480 kariet), tracker.gg (83 safe kódov + keypady), GTABase a progressbar.gg (easter eggy, stat boosty). Každá položka má odkaz na svoj zdroj. Fanúšikovské databázy — pri rozpore ver hre (Progress menu).

## Build
`python3 build.py` zloží `data/items.json` + `template.html` do `index.html`; `python3 collect.py` regeneruje dáta z lokálne stiahnutých HTML zdrojov (adresáre `raw/` a `data/raw/` nie sú v repozitári).

## Známe diery
- Mosty: 180 pomenovaných z 202
- Stick-ups: 72 obchodov z 91
- Unique races: skupiny + lokácie, nie jednotlivé trate
- Stat boosty: 6 hlavných misií
