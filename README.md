# Перá - дневник за наблюдение на птици

(Formerly „Птичи дневник“; the web address and the data are unchanged.)


A bird field-observation journal: one HTML file with a Bulgarian interface. It installs on a phone, works offline, and can share and sync journals between friends through Supabase.

## What's here

Everything sits in this one folder, and GitHub Pages publishes it as it is from `main` at https://elaypetrov.github.io/ptichi-dnevnik/ (Settings → Pages; no build step). `netlify.toml` is left over from the earlier Netlify hosting and does nothing now.

- The app: `index.html` is the whole app, `sw.js` keeps it working offline, and `manifest.webmanifest` with the three icons makes it installable.
- The database: `setup.sql` sets up sharing and sync. Safe to re-run in the Supabase SQL editor.
- The species list: built into `index.html` (`SPL`). 268 species from BSPB's Определител (Bulgarian and Latin names), with the Latin name checked against Wikipedia's „List of birds of Bulgaria“ (IOC 9.2), which also gives the English name and the family. It suggests names, fills empty fields, and links names that belong to one species when counting; it never changes a record. `species.csv` is the same list as a spreadsheet, with BSPB's older Latin names where they differ.
- The lessons: „🎓 Уроци“ in Видове. Their texts are in `index.html` (`COURSE`), written for Перá and checked against a field guide. After a shared start the path splits in two: „Определяне“ (general words for describing a bird, how to identify one and how to watch birds in the field - quoted word for word from two books, „Полеви определител на птиците на Европа, Северна Африка и Близкия изток“ and „Птиците в България“, each quote under its book's name; own drawings - `LTOPO`; nothing that only one book uses, such as its status signs or map colours) and „Животът на птиците“ (own texts with lessons quoted from „Птиците в България“ in „Клюнове и храна“ and „Крака и полет“, plus „Гнездене“, „Миграция“ and „Опазване“ quoted from the same book).
- The tests: `prepare.sh`, `setup.sh`, `run_all.sh`, `sbstack.py`, `sun.js`, `sun_check.py`, `tap_test.py`, the `test_*.py` files and two test photos. 1150 automated checks and a sunrise check, built to run in a Claude sandbox; see `TESTS.md`.

The Supabase key in `index.html` is the publishable key, meant to sit in a browser. What each person can read or change is enforced by the database rules in `setup.sql`.

## Releasing a new version

1. Bump `VER` in `index.html`. The app shows it at the bottom as „версия …“.
2. Run the tests. Every suite must end with `FAILURES: 0`.
3. If `setup.sql` changed, run it in Supabase first.
4. On the repo's main page, Add file → Upload files, and drop the changed files. A file with the same name replaces the old one. GitHub Pages publishes every commit to `main` within a minute or two (Actions → „pages build and deployment“).
5. Open the app once with signal on each device so it picks up the new version.

Change the cache name `V` in `sw.js` only when `sw.js` itself changes.

Province outlines for the eBird export come from Apache Superset's country map of Bulgaria (Apache License 2.0), simplified. Outside Bulgaria the country comes from GBIF's reverse geocoding (Natural Earth borders; in Serbia also the district, from GADM, as eBird's RS-00…24), asked once per place and kept on the phone.

Reference photos come from Wikimedia Commons through English Wikipedia's article on each species, shown with the photographer and licence as Commons requires.

## Bird sounds (xeno-canto)

The „▶ песен“ / „▶ обаждане“ buttons ask a small Supabase Edge Function, `xc` (code in `supabase/functions/xc/index.ts`), which holds the xeno-canto API key as the secret `XC_KEY` and returns only the chosen recordings' numbers and credits. The sound itself streams from xeno-canto. One-time setup: run the `xc_cache` part of `setup.sql`, create the function `xc` with that code, switch off its JWT verification, and add the secret `XC_KEY`. xeno-canto recordings are mostly CC BY-NC: fine for a free app, to be revisited if the app ever charges money.

Backups: a weekly GitHub Actions job in a separate private repository copies the database (`roles.sql`, `schema.sql`, `data.sql`); `test_restore.py` rehearses the restore.

Natura 2000 bird areas (Карта → Изследвай → място): from `natura-bg.json` next to the app - the 120 bird zones (SPA) from the Ministry of Environment and Water's Natura 2000 information system (natura2000.egov.bg, „Граници на защитени зони“, bird-zone layer of 09.2024), with Bulgarian names; outer outlines plus holes over 0.5 km², simplified to about 80 m (590 KB, about 170 KB as sent). It works offline once opened and does not depend on the EEA server. If the file is missing, the app asks the EEA map service, and if that fails, the `osm` helper. To refresh it, download the ministry's archive again and convert the „Ptici“ layer the same way.

Изследвай (GBIF) shows finds wherever you are — since 2026-11-28 its queries carry no „country=BG“; a species page's month chart and heat map stay Bulgarian, and so do the Natura 2000 outlines.

Map tiles: Esri (satellite, topo, labels and roads over satellite) and OpenStreetMap (streets, no key; light use under the OSM tile policy — revisit before the public launch).

Species list (since 2026-11-28): 425 species — the 268 of BSPB's guide (Определител) plus 145 from the official „List of the Birds Recorded in Bulgaria“ (BUNARCO, Acta Zoologica Bulgarica 61(1), 2009), Bulgarian names as the committee recommends, Latin and English from eBird's list for Bulgaria (Clements); variants from Bulgarian Wikipedia and the Ministry of Environment's lists are kept as alternative names; plus 12 rarities recorded since (BUNARCO's Report No. 1 and first records up to 2025). One more, Голяма гургулица (a single reported bird at Durankulak, December 2025, without a „first for Bulgaria“ note from BUNARCO), stands apart as not yet confirmed for Bulgaria: it records and searches like any bird and its card says „Още не е потвърден вид за България“, but it sits in its own fold at the bottom of „Всички“ („Извън списъка“), outside the count and Дървото. The Bulgarian names of these 13 come from „Полеви определител на птиците на Европа, Северна Африка и Близкия изток“, their Latin and English names from Wikipedia's list for Bulgaria (IOC). 86 accidental visitors are marked rare.

Phone notifications (since 2026-11-03.4): one-time Supabase setup in SETUP-PUSH.md (SQL `2026-11-03-push.sql`, Edge Function `supabase/functions/push`).

## „Какво видях?“ — белезите
Белезите на видовете (размер, цветове, къде) идват от `pera-belezi-za-pregled.xlsx`. След промяна в таблицата:
`python3 belezi_to_js.py pera-belezi-za-pregled.xlsx index.html` — непознати думи или размери спират всичко и се изписват с номера на реда.
