"""Fetch the satisfiable, phase-transition 3-SAT batches from UBC SATLIB."""

import hashlib
import tarfile
from pathlib import Path
from urllib.request import urlopen

BASE = "https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/"
ARCHIVES = {
    20: ("uf20-91", "be2835295e8500bb28f0314eba70bd0deaff1250b187260f7b6d0772bdf111a5"),
    50: ("uf50-218", "a40862e52dfdce78620b037254579a02dbda8182d2879433658a4c15cb00327c"),
    100: ("uf100-430", "7f691acb8c45790ef8178dd01bb362cf50da608d478be9965599131f0a763e59"),
    200: ("uf200-860", "e9555c366352154b892db52bc40a78b0f9d9cafba014375e77a7f3e7768ed72f"),
    250: ("uf250-1065", "ebe9b90d674bfd4d3cc76ed048f144e2728b1758cb8aac157c7ce38bb1d1931d"),
}


def parse_dimacs(text):
    """Read the DIMACS subset used by SATLIB, including its % terminator."""
    n = m = None
    clauses, pending = [], []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("c"):
            continue
        if line.startswith("%"):
            break
        if line.startswith("p"):
            _, kind, variables, count = line.split()
            if kind != "cnf":
                raise ValueError("Expected CNF")
            n, m = int(variables), int(count)
            continue
        for token in line.split():
            literal = int(token)
            if literal == 0:
                if len(pending) != 3 or len(set(map(abs, pending))) != 3:
                    raise ValueError("Each clause must contain three distinct variables")
                clauses.append(tuple(pending))
                pending = []
            else:
                pending.append(literal)
    if pending or n is None or len(clauses) != m:
        raise ValueError("Invalid DIMACS clause count")
    if any(abs(lit) > n for clause in clauses for lit in clause):
        raise ValueError("Variable outside DIMACS header range")
    return n, clauses


def examples(n, directory):
    """Yield the first ten numbered formulas without extracting archive paths."""
    base, expected = ARCHIVES[n]
    path = Path(directory) / (base + ".tar.gz")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(BASE + path.name, timeout=90) as response:
            data = response.read(8_000_000)
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Unexpected download for {path.name}")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected archive for {path.name}")
    with tarfile.open(path, "r:gz") as bundle:
        files = {Path(f.name).name: f for f in bundle if f.isfile()}
        for index in range(1, 11):
            name = f"uf{n}-0{index}.cnf"
            data = bundle.extractfile(files[name]).read()
            variables, clauses = parse_dimacs(data.decode("ascii"))
            if variables != n:
                raise ValueError(name)
            yield name, clauses, hashlib.sha256(data).hexdigest()
