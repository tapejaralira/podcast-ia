#!/usr/bin/env python3
"""Confere se o roteiro está pronto para virar voz e gera a versão de leitura.

Uso: python3 fluxo/conferir.py edicoes/AAAA-MM-DD/roteiro.json
Formato e regras: docs/estudo/14-roteiro-e-audio.md. Fatos são conferidos em outra etapa.
"""
import json, re, sys
from pathlib import Path

HUMORES = {"serio", "neutro", "leve"}
SONS = {"abertura", "virgula", "encerramento"}
MARCAS = {"breath", "laugh", "chuckle", "sigh", "gasp"}  # vocabulário curto (D34)
LIDAS = {"UEA", "UFAM"}  # siglas que a voz já lê bem; as demais vão escritas como se fala


def conferir(r):
    erros, avisos, falas_total, marcas_total = [], [], 0, 0
    nomes = set(r["vozes"])
    for n, p in enumerate(r["sequencia"], 1):
        if p["tipo"] == "som":
            if p["nome"] not in SONS:
                erros.append(f"parte {n}: som desconhecido '{p['nome']}'")
            continue
        b = p["id"]
        if p["humor"] not in HUMORES:
            erros.append(f"{b}: humor '{p['humor']}' inválido")
        if p.get("noticia", True) and not p.get("fontes"):
            erros.append(f"{b}: notícia sem fonte")
        for k, f in enumerate(p["falas"], 1):
            onde, t = f"{b}, fala {k} ({f['quem']})", f["texto"]
            falas_total += 1
            if f["quem"] not in nomes:
                erros.append(f"{onde}: locutor sem voz definida")
            if t.count("|") % 2:
                erros.append(f"{onde}: barra | sem par")
            marcas = re.findall(r"<([^>]+)>", t)
            marcas_total += len(marcas)
            erros += [f"{onde}: marca <{m}> fora do vocabulário" for m in marcas if m not in MARCAS]
            if re.match(r"\s*<", t):
                erros.append(f"{onde}: começa com marca (D35)")
            limpo = re.sub(r"<[^>]+>|\|[^|]*\|", " ", t)
            if re.search(r"\d", limpo):
                erros.append(f"{onde}: algarismo; escrever por extenso")
            if re.search(r"https?:|www\.|[@#%$&*/()\[\]{}]", limpo):
                erros.append(f"{onde}: símbolo ou link que a voz não lê bem")
            avisos += [f"{onde}: sigla {s}; conferir pronúncia" for s in set(re.findall(r"\b[A-Z]{2,}\b", limpo)) - LIDAS]
            avisos += [f"{onde}: frase com {len(x.split())} palavras" for x in re.split(r"[.!?]", limpo) if len(x.split()) > 32]
            if len(limpo.split()) > 75:
                avisos.append(f"{onde}: fala longa, {len(limpo.split())} palavras; soa como leitura")
    if marcas_total > falas_total / 2:
        avisos.append(f"{marcas_total} marcas em {falas_total} falas: exagero")
    return erros, avisos


def leitura(r):
    L, palavras = [f"# {r['titulo']}", "", f"Edição de {r['edicao']}", ""], 0
    for p in r["sequencia"]:
        if p["tipo"] == "som":
            L += [f"*[{p['nome']}]*", ""]
            continue
        L += [f"## {p['id']} · {p['humor']}", ""]
        for f in p["falas"]:
            L += [f"**{f['quem']}:** {f['texto']}", ""]
            palavras += len(f["texto"].split())
        L += [f"Fonte: {u}" for u in p.get("fontes", [])] + [""]
    L.insert(3, f"Cerca de {palavras / 150:.1f} min ({palavras} palavras)")
    return "\n".join(L)


if __name__ == "__main__":
    arq = Path(sys.argv[1])
    r = json.loads(arq.read_text())
    erros, avisos = conferir(r)
    arq.with_suffix(".md").write_text(leitura(r))
    for t, itens in (("ERRO", erros), ("aviso", avisos)):
        for i in itens:
            print(f"{t}: {i}")
    print(f"{len(erros)} erro(s), {len(avisos)} aviso(s). Leitura em {arq.with_suffix('.md')}")
    sys.exit(bool(erros))
