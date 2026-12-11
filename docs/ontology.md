# Ontology overview

AOPO is built from two modules that are merged into one release.
**AOP-Core** models the pathway itself: an adverse outcome pathway (AOP), its key
events and the relationships between them. **AOP-Wiki** adds what the
[AOP-Wiki](https://aopwiki.org/) records about them: stressors, assessments,
applicability, controlled value lists and free-text fields.

| Module | Edit file | Classes | Relations | Text fields | Values |
|---|---|---|---|---|---|
| AOP-Core | `src/ontology/components/aopo-core.owl` | 7 | 6 | 0 | 0 |
| AOP-Wiki | `src/ontology/components/aopo-aopwiki.owl` | 23 | 27 | 45 | 36 |

Counts are AOPO terms only, as on `main`.

## How the release is built

```mermaid
flowchart LR
  ext["Imported terms<br/>BFO, RO, IAO, OBI, COB<br/>GO, CL, UBERON, ChEBI, NCBITaxon"]
  core["AOP-Core module<br/>aopo-core.owl"]
  wiki["AOP-Wiki module<br/>aopo-aopwiki.owl"]
  edit["aopo-edit.owl<br/>wrapper"]
  rel["Release files<br/>aopo.owl, aopo-full, aopo-base, aopo-simple<br/>OWL, OBO, JSON"]
  wiki -- imports --> core
  core --> edit
  wiki --> edit
  ext --> edit
  edit -- "ODK build and reasoner" --> rel
```

AOP-Wiki terms may refer to AOP-Core terms, but AOP-Core never refers to AOP-Wiki
terms. Contributors edit only the two module files; the release files are
generated.

## AOP-Core: records about biology

AOP-Core has two layers. An AOP and a key event relationship (KER) are curated
**records**, information content entities in IAO. The key events they point to
are **biological processes** in BFO. Every arrow from a record to a process is a
kind of *is about*.

```mermaid
flowchart TB
  subgraph REC["Records: information content entities (IAO)"]
    AOP["adverse outcome pathway<br/>AOPO:0000062"]
    KER["key event relationship<br/>AOPO:0000107"]
  end
  subgraph BIO["Biology: processes and roles (BFO)"]
    KE["key event<br/>AOPO:0000105"]
    MIE["molecular initiating event<br/>AOPO:0000119"]
    AO["adverse outcome<br/>AOPO:0000061"]
    SR["stressor role<br/>AOPO:0000246"]
    AOR["adverse outcome role<br/>AOPO:0000247"]
  end
  AOP -- "has key event relationship" --> KER
  KER -- "has upstream key event" --> KE
  KER -- "has downstream key event" --> KE
  AOP -- "has molecular initiating event" --> MIE
  AOP -- "has adverse outcome" --> AO
  MIE -. "is a" .-> KE
  AO -. "is a" .-> KE
  SR -- "realized in" --> MIE
  AO -- realizes --> AOR
  classDef rec fill:#e2eff4,stroke:#17667f,color:#17212b
  classDef bio fill:#fbecdf,stroke:#a8520c,color:#17212b
  class AOP,KER rec
  class KE,MIE,AO,SR,AOR bio
```

*Molecular initiating event* and *adverse outcome* are defined classes: a key event
that has a participant bearing a stressor role is a molecular initiating event,
and a key event that realizes an adverse outcome role is an adverse outcome. The
dashed *is a* links are inferred by the reasoner. *has molecular initiating event*
and *has adverse outcome* are sub-relations of *has key event*.

## AOP-Wiki: what the AOP-Wiki records

The AOP-Wiki module attaches everything to the three core classes the AOP-Wiki is
organised around. Blue boxes are records (IAO), orange boxes are biology (BFO),
purple boxes are value lists (OBI categorical value specifications) and grey
boxes are terms from other ontologies.

### Around the adverse outcome pathway

```mermaid
flowchart LR
  AOP["adverse outcome pathway"]
  ST["stressor"]
  CH["chemical entity<br/>ChEBI"]
  SA["stressor association"]
  KA["key event relationship assessment"]
  KER["key event relationship"]
  OA["overall assessment"]
  EL["external link"]
  OS["OECD status"]
  WL["wiki license"]
  EV["evidence level"]
  ADJ["adjacency"]
  QL["quantitative understanding level"]
  AOP -- has stressor --> ST
  ST -- has chemical entity --> CH
  AOP -- has stressor association --> SA
  SA -- associates stressor --> ST
  SA -- has evidence --> EV
  AOP -- has key event relationship assessment --> KA
  KA -- assesses key event relationship --> KER
  KA -- has adjacency --> ADJ
  KA -- has quantitative understanding level --> QL
  KA -- has evidence --> EV
  AOP -- has overall assessment --> OA
  AOP -- has OECD status --> OS
  AOP -- has wiki license --> WL
  AOP -- has external link --> EL
  classDef rec fill:#e2eff4,stroke:#17667f,color:#17212b
  classDef val fill:#ece6f8,stroke:#6446ad,color:#17212b
  classDef ext fill:#eceff2,stroke:#5e6873,color:#17212b,stroke-dasharray:4 3
  classDef core stroke-width:3px
  class AOP,ST,SA,KA,KER,OA,EL rec
  class OS,WL,EV,ADJ,QL val
  class CH ext
  class AOP,KER core
```

### Around the key event

```mermaid
flowchart LR
  KE["key event"]
  KEC["key event component"]
  BP["biological process<br/>= GO biological process"]
  BO["biological object"]
  BA["biological action"]
  OL["biological organization level"]
  CT["cell term<br/>= CL cell"]
  OT["organ term<br/>= UBERON anatomical entity"]
  AS["applicability statement"]
  TX["taxonomy<br/>= NCBITaxon root"]
  SX["sex"]
  LS["life stage"]
  EV["evidence level"]
  KE -- has biological event --> KEC
  KEC -- has process --> BP
  KEC -- has object --> BO
  KEC -- has action --> BA
  KE -- has object participant --> BO
  KE -- has biological organization level --> OL
  KE -- has cell term --> CT
  KE -- has organ term --> OT
  KE -- has applicability --> AS
  AS -- applies to taxon --> TX
  AS -- applies to sex --> SX
  AS -- applies to life stage --> LS
  AS -- has evidence --> EV
  classDef rec fill:#e2eff4,stroke:#17667f,color:#17212b
  classDef bio fill:#fbecdf,stroke:#a8520c,color:#17212b
  classDef val fill:#ece6f8,stroke:#6446ad,color:#17212b
  classDef ext fill:#eceff2,stroke:#5e6873,color:#17212b,stroke-dasharray:4 3
  classDef core stroke-width:3px
  class KEC,AS rec
  class KE,BO bio
  class BA,OL,SX,LS,EV val
  class BP,CT,OT,TX ext
  class KE core
```

A key event component describes the change as a triple of process, object and
action, as the AOP-Wiki records it. Biological process, cell term, organ term and
taxonomy are AOPO names for the roots of GO, CL, UBERON and NCBITaxon.

### Around the key event relationship

```mermaid
flowchart LR
  KER["key event relationship"]
  WOE["weight of evidence"]
  QU["quantitative understanding"]
  AS["applicability statement"]
  EV["evidence level"]
  KER -- has weight of evidence --> WOE
  WOE -- has evidence --> EV
  KER -- has quantitative understanding --> QU
  KER -- has applicability --> AS
  classDef rec fill:#e2eff4,stroke:#17667f,color:#17212b
  classDef val fill:#ece6f8,stroke:#6446ad,color:#17212b
  classDef core stroke-width:3px
  class KER,WOE,QU,AS rec
  class EV val
  class KER core
```

How a KER is rated within one particular AOP (adjacency, quantitative
understanding level) is recorded on the key event relationship assessment of
that AOP, shown above.

## Value lists

The AOP-Wiki lets curators pick these values from fixed lists. Each value is a
named individual of its list.

| Value list | Values |
|---|---|
| evidence level | high, moderate, low, not specified |
| quantitative understanding level | high, moderate, low, not specified |
| adjacency | adjacent, non-adjacent |
| OECD status | under development, under review, ESCA approved, WPHA/WNT endorsed |
| wiki license | BY-SA, all rights reserved, open for adoption |
| sex | male, female, mixed, hermaphrodite, asexual, third gender, unspecific |
| biological organization level | molecular, organelle, cellular, tissue, organ, organ system, individual, population, species, communities, ecosystem, biosphere |
| biological action | values in preparation |
| life stage | values in preparation |

The OBO release files leave out these values. Use the OWL or JSON files to get them.

## Text fields

The AOP-Wiki module has 45 data properties for the AOP-Wiki's narrative and
identifier fields, such as *title*, *abstract*, *biological plausibility*,
*empirical support*, *CAS RN* and *InChIKey*. Their values are strings or
timestamps.

## Where AOPO sits in BFO

```mermaid
flowchart BT
  ice["information content entity<br/>IAO"]
  proc["process<br/>BFO"]
  role["role<br/>BFO"]
  me["material entity<br/>BFO"]
  cvs["categorical value specification<br/>OBI"]
  r["AOP, KER, stressor, key event component,<br/>applicability statement, assessments, external link"]
  k["key event, molecular initiating event,<br/>adverse outcome"]
  ro["stressor role, adverse outcome role"]
  o["biological object"]
  v["evidence level, sex, life stage, OECD status<br/>and the other value lists"]
  r -- is a --> ice
  k -- is a --> proc
  ro -- is a --> role
  o -- is a --> me
  v -- is a --> cvs
```
