# Contributing to AOPO

Thank you for helping improve the Adverse Outcome Pathway Ontology (AOPO).
There are two ways to contribute:

| You want to… | Do this |
|---|---|
| Suggest a new term, a fix or a change, without editing the ontology yourself | [Open an issue](https://github.com/InSilicoVida-Research-Lab/aopo/issues/new/choose) and pick the matching template. |
| Edit the ontology yourself | Follow the pull request workflow below. |

**Before requesting or adding a term**, check that:

- it does not already exist in AOPO or in an ontology AOPO imports, as a term or a
  synonym (search [OLS](https://www.ebi.ac.uk/ols4/) or open `aopo-full.owl` in Protégé);
- you can give a clear definition, ideally with a reference (PubMed ID, DOI);
- it is in scope: AOPs and the AOP-Wiki data model. If a similar term exists, mention it.

For writing a good issue, see the
[OBO Academy term request guide](https://oboacademy.github.io/obook/howto/term-request/).

All changes reach the `main` branch only through a **pull request (PR)** that a
maintainer reviews and merges. Contributors do not push to this repository
directly: you work in your own copy (a *fork*) and propose your changes from there.

---

## 1. One-time setup

You need:

- A [GitHub account](https://github.com/signup).
- [Git](https://git-scm.com/downloads).
- [Protégé](https://protege.stanford.edu/) 5.6 or later, to edit the ontology.
- Optional: [Docker](https://docs.docker.com/get-docker/), to run the quality checks on your own computer before opening a PR.
  The same checks run automatically on every PR, so this is not required.

Then:

1. **Fork** the repository: on
   [github.com/InSilicoVida-Research-Lab/aopo](https://github.com/InSilicoVida-Research-Lab/aopo)
   click **Fork** (top right). This creates `https://github.com/<your-username>/aopo`.
2. **Clone your fork** and connect it to the main repository (called `upstream`).
   Use a folder path **without spaces** (an ODK requirement):

   ```bash
   git clone https://github.com/<your-username>/aopo.git
   cd aopo
   git remote add upstream https://github.com/InSilicoVida-Research-Lab/aopo.git
   ```

3. **Ask for an ID range** if you will create new terms: open an issue titled
   "ID range request" with your name and ORCID. A maintainer adds a range for you to
   `src/ontology/aopo-idranges.owl`. Using your own range means that two people
   working at the same time never create the same AOPO ID.

---

## 2. How the ontology is organised

AOPO is built from three modules. Each has its own edit file:

| Module | Edit file | Contains |
|---|---|---|
| AOP-Core | `src/ontology/components/aopo-core.owl` | The BFO-aligned core: adverse outcome pathway, key event, molecular initiating event, adverse outcome, key event relationship, stressor and adverse outcome roles. |
| AOP-Wiki | `src/ontology/components/aopo-aopwiki.owl` | Everything for AOP-Wiki data: key event components, stressors, evidence and assessments, applicability, value lists and text fields. Imports AOP-Core. |
| AOP-KE (draft) | `src/ontology/components/aopo-ke.owl` | Reusable key event terms. Generated from `src/ontology/ke/key_events.tsv`: edit the table, not the OWL file. See `src/ontology/ke/README.md`. Imports AOP-Core. |

`src/ontology/aopo-edit.owl` is only a wrapper that loads both modules together
with the external ontologies AOPO uses (BFO, RO, IAO, OBI, COB, GO, CL, UBERON,
ChEBI and NCBITaxon). The release files at the top of the repository
(`aopo.owl`, `aopo-full.owl`, `aopo-core.owl`, `aopo-aopwiki.owl`, …) are
**generated automatically** after a PR is merged.

**Rules**

- Edit a term in the module that owns it. AOP-Wiki terms may refer to AOP-Core
  terms, but **AOP-Core must never refer to AOP-Wiki terms**.
- Edit only the two module files (and, if needed, an import term list; see
  section 4). **Do not edit or commit** the release files at the top level,
  `src/ontology/aopo-edit.owl`, the import modules (`src/ontology/imports/*_import.owl`)
  or the Makefiles.
- Do not add labels, definitions or parents to external terms (GO, CL, UBERON, …).
  Those come from their own ontologies through the imports.

---

## 3. Making a change

### 3.1 Start from an up-to-date branch

```bash
git checkout main
git pull upstream main          # get the latest changes
git push origin main            # keep your fork's main up to date
git checkout -b add-key-event-x # new branch for this change
```

Use one branch per topic, and keep each PR small and focused.

### 3.2 Edit in Protégé

1. Open `src/ontology/aopo-edit.owl` in Protégé (**File → Open**). Both modules and
   all imported terms load, so you see the complete ontology.
2. **Choose the module you are editing.** In the ontology selector at the top of the
   Protégé window, select:
   - `http://purl.obolibrary.org/obo/aopo/components/aopo-core.owl` for AOP-Core, or
   - `http://purl.obolibrary.org/obo/aopo/components/aopo-aopwiki.owl` for AOP-Wiki.

   Protégé saves new terms and axioms into the ontology selected here (the
   *active ontology*), so check it before every edit.
3. **Set up new term IDs** (once): **File → Preferences → New entities**:
   - Entity IRI: *Auto-generated ID*, prefix `http://purl.obolibrary.org/obo/AOPO_`, no suffix.
   - Entity label: *Same as label renderer*; tick "Use label annotation" (`rdfs:label`).
   - Auto-generated ID: *Numeric (iterative)*, 7 digits, start and end = your ID range.
4. Make your changes and **File → Save** (Ctrl+S / Cmd+S). Protégé writes them
   back to the module file.

### 3.3 OBO conventions for every new or changed AOPO term

- **ID**: `AOPO_` + 7 digits from your range. Never reuse or change an existing ID.
- **Label** (`rdfs:label`): exactly one, in English, lowercase with spaces, e.g.
  `key event relationship`. Keep acronyms and proper names as written (`OECD status`,
  `DSSTox ID`). Labels must be unique within AOPO.
- **Definition** (`definition`, IAO:0000115): exactly one, required. Use
  *"A [parent] that [what makes it different]."* Add a source (PMID, DOI or URL)
  as an annotation on the definition or with `database_cross_reference`.
- **Parent**: every class needs at least one parent (`SubClass Of`), placed under
  BFO via the existing AOPO or external classes.
- **Properties**: give every new object or data property a label, a definition,
  a domain and a range, and a parent property where one fits (e.g. RO or BFO relations).
- **Synonyms**: `has exact synonym`, `has related synonym`, etc. (oboInOwl), not
  extra labels.
- **Removing a term**: do not delete it. Mark it obsolete: prefix the label with
  `obsolete `, add `deprecated` = `true`, and add `term replaced by` or `consider`
  pointing to the replacement.

### 3.4 Using a new external term (GO, CL, UBERON, ChEBI, …)

If your change refers to an external term that AOPO does not import yet:

1. Add its ID, as a full IRI, on a new line in the matching file in
   `src/ontology/imports/`, e.g.
   `http://purl.obolibrary.org/obo/UBERON_0002107` in `uberon_terms.txt`.
2. Say so in your PR. A maintainer refreshes the import modules, which needs large
   downloads. Until then the term shows without a label in Protégé; that is expected.

### 3.5 Check your changes

```bash
git status      # only the module file(s) and any *_terms.txt you meant to change
git diff        # review the changes
```

Protégé occasionally rewrites unrelated parts of a file. If `git diff` shows
large changes you did not make, ask in your PR or an issue before committing.

Optional, if you have Docker: run the same checks as the CI on your computer
(about 1 minute, no downloads apart from the ODK Docker image the first time):

```bash
cd src/ontology
sh run.sh make IMP=false MIR=false PAT=false COMP=false test
```

`Finished running all tests successfully.` means the change passes.

### 3.6 Commit and push to your fork

Commit messages must follow [Conventional Commits](https://www.conventionalcommits.org/),
because the changelog is generated from them and a check on every PR enforces it:

```
<type>(<scope>): <short description>
```

| Type | Use for |
|---|---|
| `term` | Adding new terms |
| `feat` | New structure or a new feature (e.g. new properties or modelling pattern) |
| `fix` | Correcting an error (wrong parent, typo, bad definition) |
| `docs` | Documentation only |
| `refactor`, `chore` | Restructuring or maintenance without changing the meaning |

Scope (optional): `core` or `wiki`. Examples:

```bash
git add src/ontology/components/aopo-aopwiki.owl
git commit -m "term(wiki): add key event for hepatic steatosis"
git commit -m "fix(core): correct definition of key event relationship"
git push origin add-key-event-x
```

### 3.7 Open the pull request

1. On GitHub, open your fork. A banner offers **Compare & pull request**; click it.
   (Or go to the main repository → **Pull requests → New pull request → compare
   across forks**.)
2. Base: `InSilicoVida-Research-Lab/aopo` / `main`. Compare: your fork / your branch.
3. Fill in the PR description and checklist, and link the related issue
   (e.g. `Closes #12`).

### 3.8 Review

- **Checks**: the CI builds the ontology and runs all quality checks on your PR.
  For your first PR, a maintainer has to approve the run before it starts.
  A red ✗ means a check failed; click **Details** to see why.
- **Feedback**: the maintainer may comment or request changes. Make them in Protégé
  on the same branch, commit and `git push origin <branch>`. The PR updates
  automatically; do not open a new one.
- **Merge**: once approved and green, a maintainer merges the PR. After merging,
  the release files are rebuilt automatically. Official dated releases are
  published by the maintainers.

After your PR is merged, update your fork and delete the branch:

```bash
git checkout main
git pull upstream main
git push origin main
git branch -d add-key-event-x
```

---

## 4. For maintainers

- **Access**: contributors get the **Read** role (or none: the repository is public)
  and work from forks. Only maintainers push to `main`.
- **First-time contributors**: approve their CI run on the PR (**Approve and run**).
- **Review** with the PR checklist: correct module, ID in the contributor's range,
  OBO conventions, no release files or unrelated changes in the diff, checks green.
- **Merging**: prefer **Squash and merge**, with a Conventional Commit title, so
  `main` gets one clean commit per PR.
- **New external terms**: after merging a PR that changed a `*_terms.txt` file,
  refresh the imports locally (`cd src/ontology && sh run.sh make refresh-imports`)
  and commit the updated `src/ontology/imports/*_import.owl` files.
- **ID ranges**: add a range for each new contributor to `src/ontology/aopo-idranges.owl`.
- **Releases**: push a commit to `main` with the message `chore(release): YYYY-MM-DD`
  (e.g. `git commit --allow-empty -m "chore(release): 2026-12-15"`).
  The release workflow builds, tags and publishes the release with a changelog.

---

## Help

- Questions: [open an issue](https://github.com/InSilicoVida-Research-Lab/aopo/issues).
- Learning ontology editing: [OBO Academy](https://oboacademy.github.io/obook/),
  including the [Protégé tutorials](https://oboacademy.github.io/obook/tutorial/basic-tutorial-1/).

By contributing you agree that your contributions are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), the licence of AOPO.
