#!/usr/bin/env python3
"""Reduce the import modules to the external terms AOPO needs. Works offline.

    python3 src/scripts/trim_imports.py [EXTRA.ofn ...]

ODK's default extraction (SLME BOT) also brings everything a term depends on, for
example cancer staging systems with OBI and ammonium ions with ChEBI. This script
rewrites each src/ontology/imports/<id>_import.owl so that it holds only:

  - the terms listed in <id>_terms.txt, with their own label and definition;
  - links between kept terms. Where a parent is dropped, the nearest kept ancestor
    takes its place, so no hierarchy is lost or invented.

Run it after every refresh of the imports. EXTRA files add source axioms (OWL
functional syntax) for terms the current modules do not contain yet.
"""
import pathlib
import re
import sys

IMP = pathlib.Path(__file__).resolve().parents[1] / "ontology/imports"
OBO = "http://purl.obolibrary.org/obo/"
NAMESPACES = {"bfo": "BFO", "ro": "RO", "iao": "IAO", "obi": "OBI", "go": "GO", "cl": "CL", "uberon": "UBERON",
              "chebi": "CHEBI", "cob": "COB", "ncbitaxon": "NCBITaxon", "pato": "PATO", "pr": "PR", "pco": "PCO"}
LOGICAL = ("SubClassOf", "DisjointClasses", "SubObjectPropertyOf", "InverseObjectProperties", "ObjectPropertyDomain",
           "ObjectPropertyRange", "TransitiveObjectProperty")
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"(?:@[\w-]+|\^\^\S+?(?=[\s)]))?|[()]|[^\s()"]+')
TERM = re.compile(r"^[A-Za-z]+_\d+$")


def statements(path):
    """Yield every axiom in the file as a nested list of tokens."""
    text = path.read_text(encoding="utf-8")
    prefix = dict(re.findall(r"^Prefix\((\S*?):=<(.*?)>\)", text, re.M))
    text = re.sub(r"^#.*$", "", text[text.index("Ontology("):], flags=re.M)

    def short(t):
        if t.startswith("<"):
            t = t[1:-1]
        elif re.match(r"^[\w.-]*:[\w.-]+$", t) and t.split(":")[0] in prefix:
            t = prefix[t.split(":")[0]] + t.split(":", 1)[1]
        return t[len(OBO):] if t.startswith(OBO) else t
    stack = [[]]
    for t in TOKEN.findall(text):
        if t == "(":
            stack.append([stack[-1].pop()])
        elif t == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(t if t.startswith('"') else short(t))
    for ax in stack[0][0]:
        if isinstance(ax, list):
            yield [x for x in ax if not (isinstance(x, list) and x[0] == "Annotation")]


def leaves(x):
    return [x] if isinstance(x, str) else [t for y in x[1:] for t in leaves(y)]


def render(x):
    if isinstance(x, list):
        return f"{x[0]}({' '.join(render(y) for y in x[1:])})"
    return x if x.startswith('"') else f"obo:{x}" if TERM.match(x) else x


def clean(literal):
    return re.sub(r"(@[\w-]+|\^\^\S+)$", "", literal)


def bridge(pairs, keep):
    """Named parents of each kept term, skipping dropped ones; direct parents only."""
    up = {}
    placed = {c for c, _, own in pairs if own}  # a term's own ontology decides where it sits
    for c, p, own in pairs:
        if own or c not in placed:
            up.setdefault(c, set()).add(p)

    def reach(c, seen):
        for p in up.get(c, ()):
            if p not in seen:
                seen.add(p)
                reach(p, seen)
        return seen
    above = {c: (reach(c, set()) & keep) - {c} for c in keep}
    return [(c, p) for c in sorted(keep) for p in sorted(above[c]) if not any(p in above[q] for q in above[c] if q != p)]


def main(extra):
    keep, home = set(), {}
    for i in NAMESPACES:
        for line in (IMP / f"{i}_terms.txt").read_text().split():
            t = line.replace(OBO, "")
            if t in home:
                sys.exit(f"{t} is listed in both {home[t]} and {i}")
            keep.add(t)
            home[t] = i
    kind, labels, definitions = {}, {}, {}
    classes, props, other = set(), set(), {}
    files = [(p, p.name.split("_")[0]) for p in sorted(IMP.glob("*_import.owl"))] + [(pathlib.Path(e), "extra") for e in extra]
    for path, source in files:
        for ax in statements(path):
            op = ax[0]
            if op == "Declaration" and ax[1][1] in keep and ax[1][0] in ("Class", "ObjectProperty"):
                kind[ax[1][1]] = ax[1][0]
            elif op == "AnnotationAssertion" and len(ax) == 4 and ax[2] in keep and isinstance(ax[3], str):
                store = labels if ax[1].endswith("label") else definitions if ax[1] == "IAO_0000115" else None
                if store is not None:  # the term's own ontology wins
                    rank = 0 if source in (home[ax[2]], "extra") else 1
                    store[ax[2]] = min(store.get(ax[2], (9, 0, "")), (rank, "@" in ax[3][-4:], clean(ax[3])))
            elif op in ("SubClassOf", "SubObjectPropertyOf") and len(ax) == 3 and all(isinstance(x, str) for x in ax[1:]):
                own = source == "extra" or NAMESPACES.get(source) == ax[1].split("_")[0]
                (classes if op == "SubClassOf" else props).add((ax[1], ax[2], own))
            elif op in LOGICAL and set(leaves(ax)) <= keep:
                other[render(ax)] = ax
    missing = [t for t in sorted(keep) if t not in kind or t not in labels]
    if missing:
        sys.exit(f"No declaration or label found for: {' '.join(missing)}")
    out = {i: [] for i in NAMESPACES}
    for t in sorted(keep):
        out[home[t]] += [f"Declaration({kind[t]}(obo:{t}))", f"AnnotationAssertion(rdfs:label obo:{t} {labels[t][2]})"]
        if t in definitions:
            out[home[t]].append(f"AnnotationAssertion(obo:IAO_0000115 obo:{t} {definitions[t][2]})")
    for op, pairs in (("SubClassOf", classes), ("SubObjectPropertyOf", props)):
        for c, p in bridge(pairs, keep):
            out[home[c]].append(f"{op}(obo:{c} obo:{p})")
    for text, ax in sorted(other.items()):
        out[home[leaves(ax)[0]]].append(text)
    for i, body in out.items():
        used = set(re.findall(r"obo:(\w+)", "\n".join(body)))
        body += [f"Declaration({kind[t]}(obo:{t}))" for t in sorted(used) if t in kind and home[t] != i]
        (IMP / f"{i}_import.owl").write_text(
            f"Prefix(obo:=<{OBO}>)\nPrefix(owl:=<http://www.w3.org/2002/07/owl#>)\nPrefix(rdfs:=<http://www.w3.org/2000/01/rdf-schema#>)\n\n"
            f"Ontology(<{OBO}aopo/imports/{i}_import.owl>\n\nDeclaration(AnnotationProperty(obo:IAO_0000115))\n"
            'AnnotationAssertion(rdfs:label obo:IAO_0000115 "definition")\n' + "\n".join(sorted(set(body))) + "\n)\n", encoding="utf-8")
        print(f"{i:10}{sum(1 for t in home if home[t] == i):4} terms")


if __name__ == "__main__":
    main(sys.argv[1:])
