## Customize Makefile settings for aopo
##
## If you need to customize your Makefile, make
## changes here rather than in the main Makefile
##
## AOPO is built from two modules, each with its own edit file:
##   components/aopo-core.owl     AOP-Core (BFO-aligned core)
##   components/aopo-aopwiki.owl  AOP-Wiki module (imports AOP-Core)
## aopo-full / aopo / aopo-base / aopo-simple are the merger of both (standard ODK
## pipeline via aopo-edit.owl). In addition, each module is released on its own
## at the repository root as aopo-core.owl and aopo-aopwiki.owl.
##
## Editing rule: components only contain AOPO terms plus the minimum bridging
## axioms on external terms. Labels/definitions of external terms come from the
## import modules (src/ontology/imports), never from the components.

# ----------------------------------------
# Import modules: clean-up applied to every import module (see
# ../sparql/import-cleanup-<id>.ru): only a term's own ontology supplies its
# labels/definitions, language tags are normalised, and non-canonical
# underscore labels on oboInOwl properties are dropped. Same as the ODK
# default otherwise.
# ----------------------------------------
ANNOTATE_CONVERT_FILE = query --update $(SPARQLDIR)/import-cleanup-$(patsubst $(IMPORTDIR)/%_import.owl,%,$@).ru \
	annotate --ontology-iri $(ONTBASE)/$@ $(ANNOTATE_ONTOLOGY_VERSION) \
	convert -f ofn --output $@.tmp.owl && mv $@.tmp.owl $@

# Run after refresh-imports: keeps only the terms in <id>_terms.txt, so that
# unrelated branches and second copies of a class do not enter AOPO.
.PHONY: trim_imports
trim_imports:
	python3 ../scripts/trim_imports.py

# ----------------------------------------
# Separate module releases
# ----------------------------------------
MODULE_RELEASES = $(ONT)-core.owl $(ONT)-aopwiki.owl

# Labels/definitions (no logical axioms) of all imported external terms, so the
# standalone module files show proper names for the external terms they use.
$(TMPDIR)/import-annotations.owl: $(IMPORT_OWL_FILES) | $(TMPDIR)
	$(ROBOT) merge $(foreach f,$(IMPORT_OWL_FILES),-i $(f)) \
		remove --axioms logical --trim false -o $@

# Released module IRIs: http://purl.obolibrary.org/obo/aopo/aopo-<module>.owl
# (the component IRIs .../aopo/components/... are only used inside this repo).
$(ONT)-core.owl: $(COMPONENTSDIR)/$(ONT)-core.owl $(TMPDIR)/import-annotations.owl
	$(ROBOT) merge -i $< -i $(TMPDIR)/import-annotations.owl \
		annotate --ontology-iri $(ONTBASE)/$@ $(ANNOTATE_ONTOLOGY_VERSION) \
		convert -f owl -o $@.tmp.owl && mv $@.tmp.owl $@

# The wiki module keeps its owl:imports of AOP-Core (no merge of core content).
$(ONT)-aopwiki.owl: $(COMPONENTSDIR)/$(ONT)-aopwiki.owl $(COMPONENTSDIR)/$(ONT)-core.owl $(TMPDIR)/import-annotations.owl
	$(ROBOT) merge --collapse-import-closure false -i $< -i $(TMPDIR)/import-annotations.owl \
		annotate --ontology-iri $(ONTBASE)/$@ $(ANNOTATE_ONTOLOGY_VERSION) \
		convert -f owl -o $@.tmp.owl
	sed -i 's#$(ONTBASE)/components/$(ONT)-core.owl#$(ONTBASE)/$(ONT)-core.owl#g' $@.tmp.owl
	mv $@.tmp.owl $@

.PHONY: all_modules
all_modules: $(MODULE_RELEASES)

all_assets: $(MODULE_RELEASES)
RELEASE_ASSETS += $(MODULE_RELEASES)
CLEANFILES += $(MODULE_RELEASES)

# ----------------------------------------
# Release support (same approach as pbpko)
# ----------------------------------------
# The ODK default downloads the live PURL as the release-diff baseline. The AOPO
# PURL is not registered yet, so CI pre-seeds tmp/current-release.owl from the
# previous release; otherwise fall back to the PURL, then to an empty ontology.
$(TMPDIR)/current-release.owl:
	@if [ -s $@ ]; then \
	  echo "Using existing $@ for release diff baseline"; \
	else \
	  wget -q $(CURRENT_RELEASE) -O $@ || \
	  echo '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"/>' > $@; \
	fi

# Keep dcterms:modified in the edit file equal to the release date (VERSION).
.PHONY: update_edit_modified
update_edit_modified:
	sed -i 's/Annotation(dcterms:modified "[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]"^^xsd:date)/Annotation(dcterms:modified "$(VERSION)"^^xsd:date)/' $(SRC)

prepare_release_fast: update_edit_modified
	$(MAKE) prepare_release IMP=false PAT=false MIR=false COMP=false

# Release metadata QC: versionIRI/versionInfo/dcterms:modified/licence.
.PHONY: metadata_release_test
metadata_release_test: $(RELEASEDIR)/$(ONT).owl | $(REPORTDIR)
	$(ROBOT) verify -i $(RELEASEDIR)/$(ONT).owl --queries $(SPARQLDIR)/release-metadata-violation.sparql -O $(REPORTDIR)
