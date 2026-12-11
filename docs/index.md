# Adverse Outcome Pathway Ontology (AOPO)

An OBO-aligned ontology for adverse outcome pathways (AOPs) in computational toxicology.

## Quick start

```bash
# From a path WITHOUT spaces (ODK requirement):
cd src/ontology
./run.sh make test
./run.sh make all
```

If your checkout path contains spaces, use Docker directly (see the repository README).

## Repository layout

| Path | Description |
|------|-------------|
| `src/ontology/components/aopo-core.owl` | AOP-Core module (edit file) |
| `src/ontology/components/aopo-aopwiki.owl` | AOP-Wiki module (edit file) |
| `src/ontology/aopo-edit.owl` | Wrapper that loads both modules and the imports |
| `src/ontology/aopo-odk.yaml` | ODK project configuration |
| `src/ontology/imports/` | Import modules (BFO, RO, IAO, OBI, COB, GO, CL, UBERON, ChEBI, NCBITaxon) |
| `src/metadata/aopo.yml` | OBO PURL configuration template |

See the [ontology overview](ontology.md) for diagrams of both modules.

## Links

- [GitHub repository](https://github.com/InSilicoVida-Research-Lab/aopo)
- [Issue tracker](https://github.com/InSilicoVida-Research-Lab/aopo/issues)
- [OBO Foundry PURL](http://purl.obolibrary.org/obo/aopo.owl)

## License

Licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](https://github.com/InSilicoVida-Research-Lab/aopo/blob/main/LICENSE).
