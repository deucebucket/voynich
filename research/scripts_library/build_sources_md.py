#!/usr/bin/env python3
"""Assemble data_library/SOURCES.md from the per-group *_sources.md files (coverage table + full per-group tables)."""
import pathlib
B = pathlib.Path(__file__).resolve().parent.parent
parts = sorted((B / "data_library" / "_parts").glob("*_sources.md")) + sorted((B / "data156" / "exemplars" / "_parts").glob("*_sources.md"))
head = open(B / "data_library" / "SOURCES_HEAD.md").read()
out = [head, "\n---\n\n# Per-group source tables (verbatim from the harvesters)\n"]
for p in parts:
    out.append(f"\n\n## {p.relative_to(B)}\n\n" + p.read_text())
(B / "data_library" / "SOURCES.md").write_text("".join(out))
print("SOURCES.md", sum(len(x) for x in out), "bytes from", len(parts), "files")
