#!/usr/bin/env python3
"""Combine the AOPO modules in every useful way, reason over each, and report. Works offline.

    ROBOT="java -jar /path/to/robot.jar" python3 src/scripts/compare_modules.py

Writes to src/ontology/tmp/modules/ (not tracked by git):
  <name>.owl           the modules and external terms merged, before reasoning
  <name>-reasoned.owl  the same after ELK, with the inferred hierarchy
  example*.owl         all modules plus a small example pathway, checked with HermiT
  report.md            the comparison
"""
import csv
import os
import pathlib
import re
import shlex
import subprocess
import sys

ONT = pathlib.Path(__file__).resolve().parents[1] / "ontology"
OUT = ONT / "tmp/modules"
ROBOT = shlex.split(os.environ.get("ROBOT", "robot"))
COMBOS = {
    "1-core": ["core"],
    "2-core-wiki": ["core", "aopwiki"],
    "3-core-ke": ["core", "ke"],
    "4-core-wiki-ke": ["core", "aopwiki", "ke"],
}
CLASS = r'<owl:Class rdf:about="http://purl.obolibrary.org/obo/(AOPO_\d+)"'
PREFIX = """PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>
"""
AOPO = 'FILTER(STRSTARTS(STR(?c), "http://purl.obolibrary.org/obo/AOPO_"))'
COUNT = PREFIX + "SELECT ?type (COUNT(DISTINCT ?c) AS ?n) WHERE { VALUES ?type { owl:Class owl:ObjectProperty owl:DatatypeProperty owl:NamedIndividual } ?c a ?type . " + AOPO + " } GROUP BY ?type"
LINKS = PREFIX + "SELECT DISTINCT ?c ?cl ?p ?pl WHERE { ?c rdfs:subClassOf ?p . FILTER(isIRI(?p)) " + AOPO + " ?c rdfs:label ?cl . OPTIONAL { ?p rdfs:label ?pl } }"


TYPES = PREFIX + """SELECT ?item ?type WHERE { ?x a ?c ; rdfs:label ?item . ?c rdfs:label ?type .
FILTER(STRSTARTS(STR(?x), "http://example.org/")) """ + AOPO + " } ORDER BY ?item ?type"


def robot(*args, ok=True):
    r = subprocess.run([*ROBOT, *map(str, args)], capture_output=True, text=True)
    if ok and r.returncode:
        sys.exit(f"ROBOT failed: {' '.join(map(str, args))}\n{r.stdout}{r.stderr}")
    return r


def query(owl, sparql, name):
    q, out = OUT / f"{name}.rq", OUT / f"{name}.csv"
    q.write_text(sparql)
    robot("query", "-i", owl, "--query", q, out)
    with open(out) as f:
        rows = list(csv.DictReader(f))
    q.unlink()
    out.unlink()
    return rows


def tree(links, root):
    kids = {}
    for r in links:
        kids.setdefault(r["p"], {})[r["c"]] = r["cl"]

    def walk(node, depth):
        for c, label in sorted(kids.get(node, {}).items(), key=lambda x: x[1]):
            yield "  " * depth + f"- {label}"
            yield from walk(c, depth + 1)
    return list(walk(root, 1))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    imports = sorted((ONT / "imports").glob("*_import.owl"))
    table, trees = [], {}
    for name, modules in COMBOS.items():
        merged, reasoned = OUT / f"{name}.owl", OUT / f"{name}-reasoned.owl"
        inputs = [x for p in [*(ONT / f"components/aopo-{m}.owl" for m in modules), *imports] for x in ("-i", p)]
        robot("--catalog", ONT / "catalog-v001.xml", "merge", *inputs,
              "annotate", "--ontology-iri", f"http://purl.obolibrary.org/obo/aopo/test/{name}.owl", "-o", merged)
        r = robot("reason", "-i", merged, "--reasoner", "ELK", "--equivalent-classes-allowed", "asserted-only",
                  "--exclude-tautologies", "structural", "reduce", "-r", "ELK", "-o", reasoned, ok=False)
        for m in modules:  # every AOPO class of each module must have arrived
            want = set(re.findall(CLASS, (ONT / f"components/aopo-{m}.owl").read_text(encoding="utf-8")))
            lost = want - set(re.findall(CLASS, merged.read_text(encoding="utf-8")))
            if lost or not want:
                sys.exit(f"{name}: terms of module {m} are missing: {sorted(lost)[:5]}")
        n = {x["type"].split("#")[1]: x["n"] for x in query(merged, COUNT, "count")}
        before = {(x["c"], x["p"]) for x in query(merged, LINKS, "before")}
        row = [name, *(n.get(k, "0") for k in ("Class", "ObjectProperty", "DatatypeProperty", "NamedIndividual"))]
        if r.returncode:
            table.append([*row, "FAILED", (r.stdout + r.stderr).strip().splitlines()[0]])
        else:
            links = query(reasoned, LINKS, "after")
            new = {(x["c"], x["p"]) for x in links} - before
            table.append([*row, "passed", str(len(new))])
            trees[name] = tree(links, "http://purl.obolibrary.org/obo/AOPO_0000105")
        print(name, table[-1][-2:], flush=True)
    lines = ["# Module combinations", "",
             "AOPO terms only; external terms are left out of the counts.", "",
             "| Combination | Classes | Object properties | Data properties | Individuals | ELK | New is-a links found |",
             "|---|---|---|---|---|---|---|", *("| " + " | ".join(r) + " |" for r in table)]
    for name, t in trees.items():
        lines += ["", f"## What sits under key event: {name}", "", "- **key event**", *t]
    # Example pathway with HermiT. Only the BFO and KE imports: HermiT does not finish
    # with the full RO import, with or without the KE module.
    parts = [*(ONT / f"components/aopo-{m}.owl" for m in COMBOS["4-core-wiki-ke"]),
             ONT / "imports/bfo_import.owl", ONT / "imports/ke_import.owl", ONT / "ke/example_aop.omn"]
    robot("--catalog", ONT / "catalog-v001.xml", "merge", *(x for p in parts for x in ("-i", p)), "-o", OUT / "example.owl")
    robot("reason", "-i", OUT / "example.owl", "--reasoner", "HermiT", "--axiom-generators", "SubClass ClassAssertion",
          "-o", OUT / "example-reasoned.owl")
    lines += ["", "## Example pathway: what HermiT says each item is", "", "| Item | Type |", "|---|---|",
              *(f"| {x['item']} | {x['type']} |" for x in query(OUT / "example-reasoned.owl", TYPES, "types"))]
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.exit(any(r[5] == "FAILED" for r in table))


if __name__ == "__main__":
    main()
