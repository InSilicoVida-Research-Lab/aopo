# Changelog

All notable changes to the Adverse Outcome Pathway Ontology (AOPO) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Conventional Commits](https://www.conventionalcommits.org/).

## [Unreleased]

### Added

- ODK workflow with two separately edited modules: AOP-Core (`src/ontology/components/aopo-core.owl`) and the AOP-Wiki module (`src/ontology/components/aopo-aopwiki.owl`), merged into `aopo-full`.
- Standalone module releases `aopo-core.owl` and `aopo-aopwiki.owl`.
- Slim imports of BFO, RO, IAO, OBI, GO, CL, UBERON, ChEBI, COB and NCBITaxon.
- Automated CI build and dated release workflow.
- Contribution guide (fork and pull request workflow) and pull request template.
- Draft AOP-KE module (`src/ontology/components/aopo-ke.owl`) with 17 key event terms, generated from `src/ontology/ke/key_events.tsv`. Its `AOPO_9...` IDs are temporary.
- Imports of PATO, PCO and PR, and `make trim_imports` to keep only the external terms AOPO uses.

### Changed

- Licence changed to CC BY 4.0.
- Labels follow OBO conventions (spaces instead of underscores, lowercase except acronyms, unique).
- AOP-Wiki value individuals now use `AOPO_0300001`–`AOPO_0300036` IDs.
- `molecular initiating event` is a key event that realizes a stressor role; having a stressor as participant is no longer enough.
- `has molecular initiating event` and `has adverse outcome` point to any key event.
- `biological process` (`AOPO_0000226`) is now labelled `key event component process`; the values `organ`, `increased`, `decreased` and `occurrence` are now `organ level`, `increased action`, `decreased action` and `occurrence action`.

### Removed

- Labels and axioms that the modules injected on external terms; these now come from the imports.
- HP import.
- `cell term`, `organ term` and `taxonomy` are obsolete; use the CL, UBERON and COB terms.
- Axioms that required every key event to have a component, level, cell, organ, object and applicability, every AOP to have a stressor, and every stressor to be a chemical.
