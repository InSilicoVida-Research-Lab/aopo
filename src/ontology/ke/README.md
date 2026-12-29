# AOP-KE module (draft)

Reusable key event terms for AOPO. Each term is built from slots:
direction, characteristic, bearer, and where known a participant and a location.

| File | What it is |
|---|---|
| `key_events.tsv` | The table to edit: one row per key event term |
| `../components/aopo-ke.owl` | The module, generated from the table |
| `../imports/ke_import.owl` | The external terms the module uses |
| `example_aop.omn` | A small example pathway for testing, not part of AOPO |

## See it

Open `src/ontology/aopo-edit.owl` in Protégé. All modules load from this folder.
Use **ELK**. HermiT does not finish with the full RO import, with or without this module.

## Rebuild and compare

```bash
export ROBOT="java -jar /path/to/robot.jar"
python3 src/scripts/build_ke_module.py    # table -> module
python3 src/scripts/compare_modules.py    # reasons over each module combination
```

The second command writes one file per combination, before and after reasoning, and a
`report.md`, to `src/ontology/tmp/modules/`.

## What combining the modules shows

- **Core + KE:** the reasoner builds the hierarchy from the slots. For example, thyroxine
  decreases in serum and in brain both fall under *decreased concentration of thyroxine*.
- **Core + KE + Wiki:** the same hierarchy, and no contradiction.
- **Core ranges:** with the previous ranges, being the MIE in one AOP made a key event an MIE
  everywhere. With `has molecular initiating event` and `has adverse outcome` pointing to
  *key event*, it no longer does.
- **Description class:** it is not defined as "any information about a key event", because
  pathways and key event relationships would then be classified as descriptions.

## Open points

- **AOP-Wiki requirements reach every KE term.** The AOP-Wiki module says every key event has a
  key event component, a biological organization level, a cell term and an organ term. KE terms
  inherit this, including *decreased growth rate of population of organisms*, where a cell term
  makes little sense.
- **Temporary IDs.** All IDs starting `AOPO:9` need real ones from an assigned range.
- **Temporary imports.** `ke_import.owl` was extracted by hand from GO, CL, UBERON, PATO and RO.
  The ChEBI, PR and PCO terms in it were typed in, with only a top parent. It should be replaced
  by regular ODK imports, which means adding PATO, PR and PCO to `aopo-odk.yaml`.
- **Shared labels.** *increased*, *decreased* and *occurrence* are now labels in both PATO and the
  AOP-Wiki value lists. ROBOT report lists these as duplicate labels.
- **Makefile.** The component was added by hand. Run `make update_repo` in ODK to regenerate it.
  A separate `aopo-ke.owl` release file is not set up yet.
- **Biology and mappings** have not been reviewed by a domain expert.
