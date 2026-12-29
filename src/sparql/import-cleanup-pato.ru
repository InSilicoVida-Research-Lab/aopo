# Post-processing for imports/pato_import.owl (applied by aopo.Makefile).
# 1. Only the source ontology supplies labels/definitions for its own terms
#    (owned here: PATO); copies of labels of terms owned by another imported module are dropped, so the
#    merged release never has two (possibly outdated) labels for one term.
# 2. Labels and definitions are normalised to plain literals (no @en), so the
#    same string coming from two modules collapses into one annotation.
# 3. Non-canonical underscore labels on oboInOwl properties are dropped.
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>
DELETE { ?s ?p ?o }
WHERE {
  VALUES ?p { rdfs:label obo:IAO_0000115 }
  ?s ?p ?o .
  FILTER(isIRI(?s) && STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/"))
  # drop only terms owned by another imported module; keep everything else
  FILTER(STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/BFO_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/RO_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/IAO_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/OMO_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/OBI_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/CL_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/UBERON_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/CHEBI_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/COB_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/NCBITaxon_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/GO_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/PCO_") || STRSTARTS(STR(?s), "http://purl.obolibrary.org/obo/PR_"))
} ;
DELETE { ?s ?p ?o } INSERT { ?s ?p ?plain }
WHERE {
  VALUES ?p { rdfs:label obo:IAO_0000115 }
  ?s ?p ?o .
  FILTER(isLiteral(?o) && LANG(?o) != "")
  BIND(STR(?o) AS ?plain)
} ;
DELETE { ?s rdfs:label ?l }
WHERE {
  ?s rdfs:label ?l .
  FILTER(STRSTARTS(STR(?s), "http://www.geneontology.org/formats/oboInOwl#") && CONTAINS(STR(?l), "_"))
}
