# Third-Party Notices

Grants and In-Kind Money is licensed under Apache-2.0. This file records material of other projects that was adapted in this repository, and nothing else. Ideas and patterns learned from reading other projects are in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

`tests/test_docs.py` checks this file against the tree on every build and in CI. A file that carries a `THIRD-PARTY:` line must be listed here. A file listed here must exist and carry that line. The license text of every source is in [`licenses/`](licenses), unmodified.

Both adaptations were first made in american-business-playbook, by the same author, and reached this repository from there.

## founder-skills, Copyright 2026 lool ventures, Apache License 2.0

- Source: https://github.com/lool-ventures/founder-skills
- Commit: `9861bb5fcd7349805d787d298435053375e0288b` (v0.28.0)
- License text: `licenses/Apache-2.0-lool-ventures.txt`
- Marker: `THIRD-PARTY: founder-skills`

Derived, modified:

- `README.md`: the page structure of founder-skills' `README.md` (a header image and a badge row, one block per mode under the same four labels, getting started, what to expect on a first run, troubleshooting, privacy, contact), and its `<picture>` pattern for light and dark illustrations. The text and the illustrations are this project's.

## Skills IL, Copyright (c) 2026 Skills IL (Yootech), MIT License

- Source: https://github.com/skills-il/communication
- Commit: `cc45af1165d8fa39bb0549d4b349d57eab3f2ead`
- License text: `licenses/MIT-skills-il.txt`
- Marker: `THIRD-PARTY: skills-il`

Derived, modified:

- `tests/test_docs.py`: the nine checks of `scripts/validate-skill.sh`, written again in Python as unit tests (`AgentSkillsFormatTest`, `HebrewCompanionTest`). Three of its regular expressions are reused: the name pattern, the when-to-use pattern and the secret pattern. No shell code is included.

## Used, not distributed

Nothing in this section is copied into the repository or into the release package.

- **skill-scanner** by Cisco AI Defense (Apache-2.0), https://github.com/cisco-ai-defense/skill-scanner. It scanned the skill before release. The version and the result are in [SECURITY.md](SECURITY.md).
- **GitHub Actions**: `actions/checkout`, `actions/setup-python`, `actions/upload-artifact` and `actions/attest-build-provenance` (MIT), referenced by commit in `.github/workflows/`.
- **Inter**, the typeface of the README pictures (SIL Open Font License 1.1), and **librsvg**, which renders them. Both are installed on the machine that draws the pictures. Neither is in the repository.

## The data

Data is not code, and it is recorded here so that nobody has to look for it.

- The list of foreign suppliers in `knowledge/offset/foreign-suppliers.csv` is a transcription of an open dataset the Industrial Cooperation Authority publishes on the government data portal. `knowledge/offset/README.md` states the dataset address, the license the portal shows for it, and the publication and retrieval dates.
- Every card in `knowledge/` names its sources, each with the day it was seen and what it supports.
