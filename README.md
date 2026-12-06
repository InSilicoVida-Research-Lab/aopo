# Adverse Outcome Pathway Ontology (AOPO)

OBO-aligned ontology for adverse outcome pathways, built with the [Ontology Development Kit (ODK)](https://github.com/INCATools/ontology-development-kit). AOPO consists of two modules, each with its own edit file:

- **AOP-Core** (`aopo-core`): a minimal BFO-aligned AOP core. A key event is a process; MIE and adverse outcome are defined classes; the key-event component carries the (process, object, action) triple.
- **AOP-Wiki module** (`aopo-aopwiki`): a pluggable AOP-Wiki extension that imports AOP-Core.

`aopo-full` is the merger of both modules plus the imported external terms.

## Quick start

```bash
# From a path WITHOUT spaces (ODK requirement):
cd aopo/src/ontology
./run.sh make test_fast           # QC without refreshing imports
./run.sh make prepare_release     # full release (refreshes imports)
```

## Making changes and releases

Contributors work from a fork and propose changes through a pull request, which a
maintainer reviews and merges. Step-by-step instructions are in
[CONTRIBUTING.md](CONTRIBUTING.md).

1. Edit `src/ontology/components/aopo-core.owl` and/or `src/ontology/components/aopo-aopwiki.owl`
   (open `src/ontology/aopo-edit.owl` in Protégé to see both with the imports).
2. Commit with a [Conventional Commits](https://www.conventionalcommits.org/) message,
   e.g. `feat(core): add key event term` or `fix(wiki): correct label`
   (types: feat, term, fix, docs, refactor, chore, …), and open a pull request.
3. **CI** (`.github/workflows/qc.yml`) runs on every pull request and on `main`: it rebuilds all release files from the two modules,
   runs the ODK tests and the release-metadata check. On `main` the bot commits the
   rebuilt files (`chore(release-artifacts): refresh build outputs`).
4. **Release**: push a commit to `main` whose message is `chore(release): YYYY-MM-DD`, e.g.
   `git commit --allow-empty -m "chore(release): 2026-12-03"`.
   `.github/workflows/release.yml` builds that version, writes the diff against the previous
   release (`src/ontology/reports/release-diff.md`) and a `CHANGELOG.md` entry, tags
   `vYYYY-MM-DD` and publishes a GitHub Release with the files attached.

CI uses the committed import modules; refresh them locally when needed
(`./run.sh make refresh-imports`) and commit the result.

## Contents

| Path | Description |
|------|-------------|
| `src/ontology/components/aopo-core.owl` | **Edit file** for AOP-Core |
| `src/ontology/components/aopo-aopwiki.owl` | **Edit file** for the AOP-Wiki module |
| `src/ontology/aopo-edit.owl` | Main ODK edit file: ontology metadata and imports only (no terms) |
| `src/ontology/aopo-odk.yaml` | ODK project configuration |
| `src/ontology/aopo.Makefile` | Custom build rules (separate module releases) |
| `src/ontology/imports/` | Import modules (BFO, RO, IAO, OBI, GO, CL, UBERON, ChEBI, NCBITaxon) |
| `src/metadata/aopo.yml` | OBO PURL configuration template |

## Release files

| File | Content |
|------|---------|
| `aopo-core.owl` | AOP-Core module on its own |
| `aopo-aopwiki.owl` | AOP-Wiki module on its own (imports `aopo-core.owl`) |
| `aopo-full.owl` / `.obo` / `.json` | Merger of both modules with imports, reasoned |
| `aopo.owl` / `.obo` / `.json` | Main release (same content as `aopo-full`) |
| `aopo-base.*` | Both modules without imported external terms |
| `aopo-simple.*` | Simplified, classified hierarchy |

**Contributors**
IISPV: Shubh Sharma, Saurav Kumar, Deepika Deepika, Vikas Kumar
MU: Marvin Martens
JSI: Pance Panov

## License

This ontology is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).

