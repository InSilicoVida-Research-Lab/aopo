<!-- Thank you for contributing to AOPO! See CONTRIBUTING.md for the full guide. -->

## What does this PR change?

<!-- Short description. Link the issue it resolves, e.g. "Closes #12". -->

Closes #

## Module(s) edited

- [ ] AOP-Core (`src/ontology/components/aopo-core.owl`)
- [ ] AOP-Wiki (`src/ontology/components/aopo-aopwiki.owl`)
- [ ] Import term list(s) (`src/ontology/imports/*_terms.txt`): maintainer must refresh imports

## Checklist

- [ ] Edits are in the module that owns the terms (AOP-Core does not refer to AOP-Wiki terms)
- [ ] New terms use IDs from my assigned range
- [ ] Every new or changed AOPO term has one lowercase label, one definition (with a source if possible) and a parent
- [ ] Removed terms are obsoleted, not deleted
- [ ] No release files (`aopo*.owl/.obo/.json` at the top level), `aopo-edit.owl`, import modules or Makefiles are included
- [ ] `git diff` shows only the changes I intended
- [ ] Commit messages follow Conventional Commits (e.g. `term(wiki): add …`, `fix(core): …`)
