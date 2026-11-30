# Final project audit

## Workspace and lineage

The independent clone preserves the five upstream commits through `8666311`. The team remote is configured as `upstream` with a deliberately unusable push URL. The original Desktop clone is separate. A Desktop clone attempt failed when the sandbox denied writing `.git`, so the independent clone lives in the writable Codex workspace.

## Publishing review

The saved GitHub credential resolves to `NAV20051980`. The requested repository is intended to be private. The inherited history contains code, locally derived tables, a 46.4 MiB QA log and an India GeoJSON layer. The 46.4 MiB QA log is part of the inherited commit history. Current tracked files contain the prepared inputs. Large upstream source archives, generated caches and virtual environments are excluded. The Git object-size scan found no object above 50 MB in inherited history. No Git LFS migration is warranted.

The upstream project contains no repository licence. GitHub's public-repository terms specifically cover reproduction by forking on GitHub, while this release is requested as a separate non-fork repository. Confirm the original team's permission to rehost the complete history. Neither the inherited file nor the README establishes the provenance or terms for `data/app/india_states.geojson`. The same history carries data from multiple publishers. Verify the terms and attribution for the extracts included in it. Replacing a file in the current tree leaves its earlier objects reachable.

- [GitHub Terms of Service, section D.5](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service)
- [Government Open Data License – India, including coverage and exemptions](https://data.gov.in/Godl)
- [Original source registry](data/raw_small/source_registry.csv)

## Remaining submission work

The local application is suitable for review. Obtain project and data redistribution clearance, verify the private push, and run the cloud deployment checks if hosting is needed. Document the limited Government cohorts in the submission. Additional compatible Government outcomes and facility or monetary-poverty links remain research gaps.

## Remote status

Created and verified [NAV20051980/DEV_AAT](https://github.com/NAV20051980/DEV_AAT) as a private, independent repository. The remote remains empty pending redistribution clearance. The local `origin` points to this repository. No history or files were sent to either remote.

## Faculty revision and final publication checkpoint

The current working tree uses the openly licensed DataMeet boundary distributed through geoBoundaries. The original blob remains reachable. See the exact boundary and [release disposition](docs/PUBLICATION_CLEARANCE.md) for publisher extracts and historical objects. The ten-question evidence package passed local verification. Final project readiness is 91/100. Team authorization and approval to prepare a clean-history release were confirmed. The publisher data remains outside the independently tested publication tree.

## Verified GitHub publication

The separate clean-history root commit `bce6e11cbba82e0d001d79120fd070d29139c1b8` was pushed to private `NAV20051980/DEV_AAT:main` after team authorization and approval of the clean-history publication. GitHub's recursive tree matched all 33 local file paths and blob IDs. The sole remote branch was main. No inherited commits, publisher datasets or row-bearing chart exports were sent. The annotated working history remains local.

The safe publication checkout starts with a setup screen before an authorised mount is attached. All eleven production views and the academic regression suite passed with the local authorised dataset mounted. Full cloud data hosting remains pending publisher clearance and provision of an accessible private mount.
