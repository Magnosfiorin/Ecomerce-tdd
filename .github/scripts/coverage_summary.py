#!/usr/bin/env python3
"""Lê o jacoco.csv, gera tabela em Markdown e falha se a cobertura ficar abaixo do mínimo."""
import csv
import os
import sys
from collections import defaultdict

csv_path = sys.argv[1]
out_path = sys.argv[2] if len(sys.argv) > 2 else "coverage.md"
minimo = float(os.environ.get("MIN_COVERAGE", "0"))

def pct(covered, missed):
    total = covered + missed
    return 100.0 * covered / total if total else 100.0

pacotes = defaultdict(lambda: defaultdict(int))
with open(csv_path, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        p = pacotes[row["PACKAGE"]]
        for k in ("INSTRUCTION", "BRANCH", "LINE", "METHOD"):
            p[k + "_C"] += int(row[k + "_COVERED"])
            p[k + "_M"] += int(row[k + "_MISSED"])

total = defaultdict(int)
linhas = []
for nome in sorted(pacotes):
    p = pacotes[nome]
    for k, v in p.items():
        total[k] += v
    linhas.append(
        f"| `{nome}` | {pct(p['INSTRUCTION_C'], p['INSTRUCTION_M']):.1f}% "
        f"| {pct(p['BRANCH_C'], p['BRANCH_M']):.1f}% "
        f"| {pct(p['LINE_C'], p['LINE_M']):.1f}% "
        f"| {pct(p['METHOD_C'], p['METHOD_M']):.1f}% |"
    )

geral = pct(total["INSTRUCTION_C"], total["INSTRUCTION_M"])
ok = geral >= minimo
md = [
    "<!-- cobertura-jacoco -->",
    "## 📊 Cobertura de código (JaCoCo)",
    "",
    f"**Cobertura geral (instruções): {geral:.1f}%** — mínimo exigido: {minimo:.0f}% "
    + ("✅" if ok else "❌"),
    "",
    "| Pacote | Instruções | Branches | Linhas | Métodos |",
    "|---|---|---|---|---|",
    *linhas,
    f"| **TOTAL** | **{geral:.1f}%** "
    f"| **{pct(total['BRANCH_C'], total['BRANCH_M']):.1f}%** "
    f"| **{pct(total['LINE_C'], total['LINE_M']):.1f}%** "
    f"| **{pct(total['METHOD_C'], total['METHOD_M']):.1f}%** |",
    "",
    "_Relatório HTML completo: artefato `jacoco-report` deste run._",
]
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")
print("\n".join(md))
if not ok:
    print(f"::error::Cobertura {geral:.1f}% abaixo do mínimo de {minimo:.0f}%")
    sys.exit(1)
