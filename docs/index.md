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
| `src/ontology/aopo-edit.owl` | Editor ontology |
| `src/ontology/aopo-odk.yaml` | ODK project configuration |
| `src/ontology/imports/` | Import modules (RO, IAO, ChEBI, HP) |
| `src/metadata/aopo.yml` | OBO PURL configuration template |

## Links

- [GitHub repository](https://github.com/InSilicoVida-Research-Lab/aopo)
- [Issue tracker](https://github.com/InSilicoVida-Research-Lab/aopo/issues)
- [OBO Foundry PURL](http://purl.obolibrary.org/obo/aopo.owl)

## License

Licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](https://github.com/InSilicoVida-Research-Lab/aopo/blob/main/LICENSE).
