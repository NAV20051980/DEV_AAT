# Final test report

| Check | Passed | Failed | Method |
|---|---:|---:|---|
| Previous interaction scenarios | 73 | 0 | 69 Streamlit cases, with the old Overview alias mapped to the equivalent view, plus the four corresponding browser navigation checks |
| New scope and statistical regression tests | 12 | 0 | Python unittest and Streamlit AppTest |
| Desktop route smoke checks | 11 | 0 | In-app browser on the fresh-install server |
| Notebook code cells | 11 | 0 | Jupyter nbconvert using a newly started kernel |
| Prepared-data build scripts | 2 | 0 | From cleaned input through post-processing |
| Fresh Python 3.13 environment | 1 | 0 | Installation, pip check and local Streamlit health response |
| Browser CSV download | 1 | 0 | Data Explorer search for Bihar exported 103 data rows, all for Bihar |

Desktop views rendered at 1440 px. At 1280 px and 768 px the tested route content fit the document viewport. The 390 px mobile views fit the document viewport; one automated sidebar interaction for Overview timed out, and the same route rendered when opened directly. These checks cover sampled widths and do not constitute a full accessibility audit.

The notebook kernel emitted a sandbox warning when inspecting OS processes. nbconvert exited successfully and saved all executed code cells. The inherited Streamlit runner also logs deprecation notices for older plotting parameters. There is no cloud-runtime verification.

Screenshots are in `docs/screenshots/`. The baseline image shows the original Overview. Current images cover the home page, the Overview and map, trends, state comparison, progression, gender, poverty, Government-school insights, research findings, the data explorer and methodology.

## Faculty and publication revision

- The interaction matrix reran with 69 of 69 automated cases passing. All 11 named routes rendered in the final browser, covering the four original navigation scenarios.
- The unittest suite passed all 15 tests. The three new tests independently recompute the ten headline findings from CSV rows, cover each selectable year and render every question including a year change.
- The 390 px browser reproduced the prior Home-to-Overview path using the sidebar and also verified the in-page compact selector in both directions. The Overview document width was 390 px at that viewport.
- The rebuilt coverage map matches all 36 supplied polygons. The national aggregate and the two separately named historical UTs are left unmapped. This avoids assigning historical records to a merged geometry.
- The local server returned a healthy response. A publication-only file set and its hosted deployment remain unverified pending rights decisions. The private origin had no branches at verification.
- The browser downloaded the Q1 evidence CSV and verified seven data rows.
- The exact 33-file publication tree passed a code-only setup smoke test and rendered all 11 views when connected to the authorised local dataset. GitHub confirmed the private remote tree matched all 33 local paths and blob IDs after push.
