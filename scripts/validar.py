#!/usr/bin/env python3
"""Confere se cada skill está completa e listada no catálogo e no marketplace."""
import json, re, sys
from pathlib import Path

raiz = Path(__file__).resolve().parent.parent
readme = (raiz / "README.md").read_text(encoding="utf-8")
mercado = json.loads((raiz / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
listadas = {s for p in mercado["plugins"] for s in p["skills"]}
erros = []

for pasta in sorted(p for p in (raiz / "skills").iterdir() if p.is_dir()):
    nome, md = pasta.name, pasta / "SKILL.md"
    if not md.exists():
        erros.append(f"{nome}: falta SKILL.md")
        continue
    topo = re.match(r"---\n(.*?)\n---\n", md.read_text(encoding="utf-8"), re.S)
    campos = dict(l.split(":", 1) for l in topo[1].splitlines() if ":" in l) if topo else {}
    if campos.get("name", "").strip().strip('"') != nome:
        erros.append(f"{nome}: name diferente da pasta")
    if not campos.get("description", "").strip():
        erros.append(f"{nome}: falta description")
    if f"(skills/{nome})" not in readme:
        erros.append(f"{nome}: fora do catálogo no README")
    if f"./skills/{nome}" not in listadas:
        erros.append(f"{nome}: fora do marketplace.json")

print("\n".join(erros) or "Tudo certo.")
sys.exit(bool(erros))
