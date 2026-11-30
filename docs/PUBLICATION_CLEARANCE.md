# Publication clearance and data retrieval

The independent workspace is the academic evidence copy. Release verification applies separately to the exact Git tree and reachable commit history destined for GitHub. The inherited branch contains the original unlicensed map and publisher extracts. The team authorized rehosting its code, and the user approved a separate clean-history publication. The inherited branch remains in the academic workspace.

| Material | Inspection and release handling |
|---|---|
| Original project code and commits | No repository licence or written team permission is recorded. Obtain confirmation from the original team before rehosting. Preserve name and contribution attribution in either release form. GitHub public access and fork rights are insufficient evidence for this separate non-fork release. |
| Original India GeoJSON | Historical commit `0970862` lacks provenance for this object. Exclude the original blob and any derived screenshots showing it if a clean-history copy is approved. See the credited DataMeet replacement in MAP_ATTRIBUTION.md. |
| UDISE+ and Ministry of Education | The source registry points to UDISE+ API captures, dashboards, and Ministry tables. Public access alone did not establish a licence for every captured table. Exclude unverified row-level extracts and their ready-to-use copies from a clean release. Start at the UDISE+ official archive and use the table, edition and period identified in the local source register. Use a rights-cleared publication of the same series where available. |
| NITI Aayog, RBI and poverty tables | NITI Aayog requests permission for portal material. RBI permits accurate, unmodified reproduction of its materials with attribution and excludes third-party copyright. The local series is transformed and includes overlapping source editions. Keep raw, app and notebook MPI tables outside the release pending source-specific clearance, or reproduce from an approved copy of the NFHS-5 table with the documented one-row-per-jurisdiction rule. |
| Parliament, Kerala, CAG and other publisher records | Dataset scopes include Government dropout, district records and a distinct Tamil Nadu retention series. Refer to Lok Sabha Q2444, Kerala Economic Review and the CAG School Education audit through the publisher websites. Obtain source-specific clearance before hosting local extracts or derived downloadable tables whose terms remain unclear. |
| QA archives and prepared copies | Exclude unnecessary QA logs, raw archives, test snapshots, legacy screenshots and any embedded row-level chart artifacts from a distribution directory until the contents are approved. These are kept in the academic working copy. The largest inherited blob is `duplicate_records_log.csv` (48,686,083 bytes). |
| Local audit and Git metadata | Pattern scans found no common credential tokens or private-key files in the inspected paths and reachable committed trees. Historical Git author fields contain contributor contact identifiers. A clean-history release should credit contributor names and roles in documentation and avoid copying private contact data. |

## Retrieval and build after clearance

1. Obtain publisher material from the official links below, or use the locally authorised frozen extracts from the project team. For the exact source titles, editions, source rows and required input names, use `data/raw_small/source_registry.csv`, `cleaned_dataset_scope_register.csv`, and the attribution fields in the local academic copy.
2. Provide approved cleaned inputs to the documented `data/raw_small/` schemas. Use `scripts/build_app_data.py` followed by `scripts/apply_fixes_and_map.py`. Keep indicator definitions, scopes and missingness intact. The large frozen raw archives are not required for the local dashboard.
3. After local validation, determine which data may be served to private app users. The export HTML and charts can contain actual plotted rows. Check their permissions before bundling, even if the underlying CSVs are excluded. Run the fresh install and release smoke test over the final allowed file set.
4. An approved clean-history release must use a separate publication workspace, an explicit allowlist and a fresh root commit. Verify its tree, object list and contributor notice before pushing to the already-private destination. The academic workspace and inherited history are retained for local attribution.

- [UDISE+ official archive](https://dashboard.udiseplus.gov.in/udiseplus-archive/)
- [Government Open Data License coverage and exceptions](https://data.gov.in/Godl)
- [NITI Aayog copyright policy](https://www.niti.gov.in/copyright-policy)
- [RBI copyright policy](https://www.rbi.org.in/Scripts/Disclaimer.aspx)
- [Lok Sabha Q2444](https://www.sansad.in/getFile/loksabhaquestions/annex/179/AU2444.pdf?source=pqals)
- [Kerala State Planning Board Economic Review](https://spb.kerala.gov.in/economic-review/)
- [CAG School Education in Tamil Nadu](https://cag.gov.in/uploads/download_audit_report/2022/Report-No-10-of-2022-School-Education-2020-21-English-064427c54a43990.22472310.pdf)
- [GitHub Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service)
