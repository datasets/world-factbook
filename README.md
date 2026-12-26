The CIA ended the World Factbook on 4 February 2026, after more than 60 years. This is its last available snapshot as data, from 22 January 2026: key figures for 197 countries, 57 dependencies and other areas, the EU, five oceans and the world, plus every one of its 221 fields as text. It shows a world split by age: in 107 of 196 countries women now have fewer than 2.1 children on average, roughly the level at which a population replaces itself without migration, and those countries hold about 70% of the 196 countries' combined population (2024 and 2025 figures). The median person is 15 years old in Niger and 50 in Japan.

## What stands out

- **Most countries are now below replacement fertility (about 2.1).** 107 of 196 countries have a fertility rate under 2.1 children per woman (2025 estimates for all but Western Sahara, 2020), and 38 are under 1.5. South Korea is the lowest at 0.68; Niger the highest at 6.55, followed by Somalia (6.38) and Angola (5.45). All 21 countries above 4 are in Africa, apart from Afghanistan.
- **A 42-year gap in median age.** The median age is 15 in Niger, 16 in Somalia and Uganda, against 47 in South Korea, 50 in Japan and 58 in Monaco. 24 countries have a median age under 20; 17 are over 45.
- **India is the most populous country.** 1.419 billion people against China's 1.407 billion (2025 estimates), out of 8.06 billion in the world (2024).
- **Life expectancy ranges from 54 to 90 years.** Afghanistan (54), the Central African Republic (56) and Somalia (57) are lowest; Monaco (90), Singapore (87) and Japan (85) highest.
- **Income per person varies more than 150-fold.** Real GDP per person (purchasing power parity, in 2021 dollars) is about $800 in Burundi and $1,100 in the Central African Republic, against $128,200 in Luxembourg and $132,600 in Singapore. This compares the 185 countries the Factbook gives in 2021 dollars; Yemen ($200) and Monaco ($270,100) are among the ten it gives in another year's dollars.

## Data

- `data/countries.csv`: one row per entity (261 rows): Factbook code, ISO 3166-1 alpha-3 code, name, type, Factbook region and capital, and 25 key figures, each (apart from area) with the year the Factbook gives for it: area, population, median age, population growth, birth, death and net migration rates, urban share, life expectancy, infant mortality, fertility rate, adult obesity, GDP (purchasing power parity, per person and at official exchange rates), GDP growth, inflation, unemployment, public debt, exports, imports, military spending, electricity access, CO2 emissions and internet users.
- `data/fields.csv`: every field for every entity as text, including the Factbook's notes, one row per entity, section, field and part of the field (76,241 rows): the whole Factbook in one table, from "Background" and "Climate" to "Exports - partners" and "Military service age and obligation". HTML is removed; the text is otherwise as published.

`type` separates 197 countries from 57 dependencies and special areas, the European Union, the oceans and the world. A country here is an entity with an ISO 3166-1 code and no dependency status in the Factbook, plus Kosovo (which has no ISO code); Antarctica, the Gaza Strip and the West Bank are counted as special areas. It is not a statement on sovereignty.

## Caveats

- **Years differ by field and by country.** Most demographic figures are 2025 estimates (population is 2024 or 2025 for countries, older for some territories), GDP mostly 2024, obesity 2016, and small territories often older (the Falklands' life expectancy is for 2017). Apart from area, each figure in `countries.csv` has a year column, blank where the source gives no year.
- **Most figures are estimates, not national statistics.** The Factbook compiled them from US agencies (among them the Census Bureau), international bodies and other sources, and the 2025 demographic figures are projections. They can differ from UN or national figures.
- **The key figures are parsed from text.** Where the Factbook gives only prose (North Korea's military spending: "an estimated 20-30% of GDP"), the number is left blank; the text is in `fields.csv`. Values are as published, including the Factbook's rounding (GDP per person usually to the nearest $100).
- **GDP per person is not on one basis for every country.** The Factbook gives 185 countries in 2021 dollars, but Cuba, Eritrea, Liechtenstein, Monaco, North Korea, South Sudan, Venezuela and Yemen in 2015 dollars, Turkmenistan in 2017 dollars and Taiwan in current dollars. Some of these don't fit the Factbook's own totals: Yemen's GDP divided by its population is about $540, not $200, and Taiwan's about $74,000, not $32,300. Leave them out when ranking countries. The note for each is in `fields.csv`.
- **This is not the CIA's own file.** The CIA's site and its downloadable archives now redirect to a farewell page. The data come from factbook.json, an open project that copied the Factbook's site data every week; its last update was 22 January 2026, two weeks before the shutdown, so any changes the CIA made after that are missing.

## Source and licence

Central Intelligence Agency, The World Factbook, last snapshot before shutdown (the site closed on 4 February 2026: [CIA farewell notice](https://www.cia.gov/stories/story/spotlighting-the-world-factbook-as-we-bid-a-fond-farewell/)), as captured by [factbook.json](https://github.com/factbook/factbook.json) at commit [144d6977](https://github.com/factbook/factbook.json/tree/144d6977b2b01ac1cbd220de754c0a005616760b) (last data update 22 January 2026), retrieved 12 December 2026. ISO codes matched with DataHub's [country-codes](https://datahub.io/core/country-codes) dataset.

Licence: public domain. The Factbook's [copyright page](http://web.archive.org/web/20251229164417/https://www.cia.gov/the-world-factbook/about/copyright-and-contributors/) said: "Factbook data, including photos and maps, is the public domain and may be copied freely without permission from the Central Intelligence Agency (CIA)." The CIA seal may not be copied without permission. The factbook.json compilation is dedicated to the public domain (CC0 1.0). Suggested credit, following the CIA's citation model: The World Factbook. Washington, DC: Central Intelligence Agency, 2026.

## Upkeep

Frozen snapshot: the Factbook will not be updated again. The source tarball (SHA-256 in `archive/sources.json`), the CIA's copyright page and farewell notice are kept in the repository's `archive/` folder, and `scripts/build.py` rebuilds both tables from them.
