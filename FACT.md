# Fact check: world-factbook

Claims to check: the README lede and "What stands out", the `description` and the view (title, annotations) against `data/countries.csv`.

Rebuild: see `archive/PROVENANCE.md`; `git diff --stat data/` must be empty.

Cross-checks against the source JSON (in the tarball): `africa/ng.json` People and Society > Total fertility rate = "6.55 children born/woman (2025 est.)"; `east-n-southeast-asia/ks.json` = 0.68; `south-asia/in.json` Population total = 1,419,316,933 (2025 est.); `east-n-southeast-asia/ch.json` = 1,407,181,209; `europe/mn.json` Median age total = 57.5. Internet Archive copies of cia.gov pages from January 2026 should match.
