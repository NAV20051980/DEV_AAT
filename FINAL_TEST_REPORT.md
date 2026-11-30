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
