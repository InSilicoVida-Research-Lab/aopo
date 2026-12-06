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

### Changed

- Licence changed to CC BY 4.0.
- Labels follow OBO conventions (spaces instead of underscores, lowercase except acronyms, unique).
- AOP-Wiki value individuals now use `AOPO_0300001`–`AOPO_0300036` IDs.

### Removed

- Labels and axioms that the modules injected on external terms; these now come from the imports.
- HP import.
