# AOP-KE module (draft)

Reusable key event terms for AOPO. Each term is built from slots:
direction, characteristic, bearer, and where known a participant and a location.

| File | What it is |
|---|---|
| `key_events.tsv` | The table to edit: one row per key event term |
| `../components/aopo-ke.owl` | The module, generated from the table |
| `../imports/*_terms.txt` | The external terms AOPO uses, one list per source ontology |
| `example_aop.omn` | A small example pathway for testing, not part of AOPO |

## See it

Open `src/ontology/aopo-edit.owl` in Protégé. All modules load from this folder.
ELK and HermiT both finish within seconds.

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
- **MIE:** a key event is an MIE when it *realizes* a stressor role. The earlier definition only
  asked for a participant with that role, so every later event involving the chemical became an MIE.

## Modelling rules

- **One class per thing.** Use the term from GO, CL, UBERON, PATO, ChEBI, PR or PCO directly. Do not
  add an AOPO class that means the same.
- **Terms are not records.** A key event term is a kind of process. What AOP-Wiki recorded about it
  is data, and goes in a *key event component*.
- **Only state what is always true.** "Every key event has a cell term" is false for a population
  decline. Whether a record is complete is a data check (SHACL), not an axiom.
- **Imports hold only what AOPO uses.** Add the ID to `../imports/<id>_terms.txt`. After an ODK
  import refresh, run `make trim_imports`.

## Open points

- **For the group:** `stressor` is an information entity, but its name reads like the chemical itself.
  *Stressor record* would be clearer.
- **For the group:** `adverse outcome` is defined through a role realized in the event, and the role
  through the adverse outcome. The definition needs an independent criterion.
- **For the group:** the AOP-Wiki module still says that every AOP has an OECD status, an assessment,
  a licence and an external link, and similar for relationships. This fits AOP-Wiki, not AOPs in general.
- **Temporary IDs.** All IDs starting `AOPO:9` need real ones from an assigned range.
- **Thyroxine.** `CHEBI:30660` is thyroxine without stereochemistry. Confirm whether L-thyroxine is meant.
- **Hand-typed terms.** The ChEBI and PR terms were typed in, with only a top parent. Check them at
  the first ODK import refresh.
- **Makefile.** PATO, PCO and PR were added to the lists by hand. Run `make update_repo` in ODK to
  generate their download rules. A separate `aopo-ke.owl` release file is not set up yet.
- **Biology and mappings** have not been reviewed by a domain expert.
