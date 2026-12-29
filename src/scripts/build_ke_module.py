#!/usr/bin/env python3
"""Generate the AOP-KE module from the slot table. Works offline.

    ROBOT="java -jar /path/to/robot.jar" python3 src/scripts/build_ke_module.py

Reads  src/ontology/ke/key_events.tsv, one row per key event term.
Writes src/ontology/components/aopo-ke.owl. Every external term in the table must
already be listed in its src/ontology/imports/<id>_terms.txt.

Each row gives one class. Label, definition and logic all come from the same slots,
so they cannot disagree. What a source recorded about a key event is data, and belongs in
a key event component (AOPO:0000106, AOP-Wiki module), not in a second class here.
"""
import csv
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile

ONT = pathlib.Path(__file__).resolve().parents[1] / "ontology"
KEY_EVENT = "obo:AOPO_0000105"
# direction: (relation, verb used in the definition)
DIRECTION = {
    "increased": ("obo:RO_0019001", "increases"),
    "decreased": ("obo:RO_0019002", "decreases"),
    "altered": ("obo:RO_0019000", "changes"),
}
PARTICIPANT = {"enabled by": "obo:RO_0002333", "has primary input": "obo:RO_0004009"}
CHARACTERISTIC_OF, PART_OF, OCCURS_IN = "obo:RO_0000052", "obo:BFO_0000050", "obo:BFO_0000066"

HEADER = """Prefix: obo: <http://purl.obolibrary.org/obo/>
Prefix: owl: <http://www.w3.org/2002/07/owl#>
Prefix: rdfs: <http://www.w3.org/2000/01/rdf-schema#>
Prefix: dcterms: <http://purl.org/dc/terms/>
Prefix: skos: <http://www.w3.org/2004/02/skos/core#>
Prefix: oboInOwl: <http://www.geneontology.org/formats/oboInOwl#>
Ontology: <http://purl.obolibrary.org/obo/aopo/components/aopo-ke.owl>
  Import: <http://purl.obolibrary.org/obo/aopo/components/aopo-core.owl>
  Annotations: dcterms:title "AOPO AOP-KE module",
    dcterms:description "Reusable key event terms for AOPO, built from fixed slots. Draft: IDs starting AOPO:9 are temporary.",
    dcterms:license <https://creativecommons.org/licenses/by/4.0/>
"""


def iri(curie):
    return "obo:" + curie.replace(":", "_")


def quote(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def bearer(r):
    """Bearer, with its participant and location."""
    parts = [iri(r["bearer"])]
    if r["participant"]:
        parts.append(f"({PARTICIPANT[r['participant_relation']]} some {iri(r['participant'])})")
    if r["location"]:
        rel = OCCURS_IN if r["bearer"].startswith("GO:") else PART_OF
        parts.append(f"({rel} some {iri(r['location'])})")
    return parts[0] if len(parts) == 1 else "(" + " and ".join(parts) + ")"


def phrase(r):
    """[characteristic] of [bearer] (enabled by/to [participant]) (in [location])"""
    text = f"{r['characteristic_label']} of {r['bearer_label']}"
    if r["participant"]:
        text += (" to " if r["bearer_label"] == "binding" else f" {r['participant_relation']} ") + r["participant_label"]
    return text + (f" in {r['location_label']}" if r["location"] else "")


def term(r):
    relation, verb = DIRECTION[r["direction"]]
    event = iri(r["id"])
    label = f"{r['direction']} {phrase(r)}"
    ann = [f"rdfs:label {quote(label)}",
           f"obo:IAO_0000115 {quote(f'A key event that {verb} the {phrase(r)}.')}"]
    ids = [("exact", k) for k in r["aopwiki_exact"].split("|") if k] + [("close", k) for k in r["aopwiki_close"].split("|") if k]
    ann += [f"skos:{m}Match <https://identifiers.org/aop.events:{k}>" for m, k in ids]
    titles = [t for t in r["aopwiki_titles"].split("|") if t]
    syn = "hasRelatedSynonym" if r["aopwiki_close"] else "hasExactSynonym"
    ann += [f"oboInOwl:{syn} {quote(t)}" for t in dict.fromkeys(titles)]
    out = f"\nClass: {event}\n  Annotations: " + ",\n    ".join(ann)
    out += (f"\n  EquivalentTo: {KEY_EVENT} and ({relation} some "
            f"({iri(r['characteristic'])} and ({CHARACTERISTIC_OF} some {bearer(r)})))\n")
    if r["location"]:
        out += f"  SubClassOf: {OCCURS_IN} some {iri(r['location'])}\n"
    return label, out


def convert(text, expected):
    """Turn the Manchester text into the RDF/XML component, and check nothing was lost.

    ROBOT does not stop on a syntax error here: it tries other formats and can
    write a nearly empty file. So count the terms before replacing the module.
    """
    with tempfile.TemporaryDirectory() as d:
        src, out = pathlib.Path(d, "ke.omn"), pathlib.Path(d, "ke.owl")
        src.write_text(text, encoding="utf-8")
        subprocess.run([*shlex.split(os.environ.get("ROBOT", "robot")), "--catalog", str(ONT / "catalog-v001.xml"),
                        "convert", "-i", str(src), "-f", "owl", "-o", str(out)], check=True)
        owl = out.read_text(encoding="utf-8")
        found = set(re.findall(r'<owl:Class rdf:about="http://purl.obolibrary.org/obo/(AOPO_9\d+)"', owl))
        if len(found) != expected:
            sys.exit(f"Expected {expected} AOPO classes, got {len(found)}: the generated text did not parse. Nothing written.")
        (ONT / "components/aopo-ke.owl").write_text(owl, encoding="utf-8")


def main():
    with open(ONT / "ke/key_events.tsv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    made = [term(r) for r in rows]
    for what, values in (("ID", [r["id"] for r in rows]), ("label", [m[0] for m in made])):
        repeated = {v for v in values if values.count(v) > 1}
        if repeated:
            sys.exit(f"Repeated {what}: {repeated}")
    body = "".join(m[1] for m in made)
    used = sorted(set(re.findall(r"obo:([A-Z]+_\d+)", body)))
    decl = "".join(f"AnnotationProperty: {p}\n" for p in
                   ("rdfs:label", "obo:IAO_0000115", "skos:exactMatch", "skos:closeMatch", "oboInOwl:hasExactSynonym",
                    "oboInOwl:hasRelatedSynonym", "dcterms:title", "dcterms:description", "dcterms:license"))
    external = [u for u in used if not u.startswith(("AOPO_", "IAO_0000115"))]
    listed = "".join(p.read_text() for p in (ONT / "imports").glob("*_terms.txt")).split()
    absent = [u for u in external if f"http://purl.obolibrary.org/obo/{u}" not in listed]
    if absent:
        sys.exit(f"Add these to the import term lists first: {absent}")
    for u in external + ["AOPO_0000105"]:
        prop = u.startswith("RO_") or u in ("BFO_0000050", "BFO_0000066")
        decl += f"{'ObjectProperty' if prop else 'Class'}: obo:{u}\n"
    convert(HEADER + decl + body, len(rows))
    print(f"{len(rows)} key event terms, {len(external)} external terms")


if __name__ == "__main__":
    main()
