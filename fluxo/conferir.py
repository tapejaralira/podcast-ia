#!/usr/bin/env python3
"""Confere se o roteiro está pronto para virar voz e gera a versão de leitura.

Uso: python3 fluxo/conferir.py edicoes/AAAA-MM-DD/roteiro.json
Formato e regras: docs/estudo/14-roteiro-e-audio.md. Fatos são conferidos em outra etapa.
"""
import json, re, sys
from pathlib import Path

HUMORES = {"serio", "neutro", "leve"}
PARTES = ["abertura", "noticias", "despedida"]
PASSAGENS = {"corte", "gancho", "vinheta"}
LIMITE_DESCRICAO = 4000
# expressões de passagem que cansam se repetidas no mesmo episódio
PASSAGEM_FEITA = re.compile(r"mud(?:ar|ando) de assunto|pr[óo]xima not[íi]cia|e agora a gente vai|por falar (?:em|nisso)|vamos (?:pra|para a) pr[óo]xima", re.I)
LIMITE_TRECHO = 450  # ~3 min; valor inicial, ajustar depois de ouvir
VEICULOS = {"g1.globo.com": "g1 Amazonas", "portaldoholanda": "Portal do Holanda", "acritica.com": "A Crítica",
            "portalmarcossantos": "Portal do Marcos Santos", "diariodacapital": "Diário da Capital",
            "manaus.am.gov.br": "Prefeitura de Manaus", "agenciaamazonas": "Agência Amazonas", "fvs.am": "FVS-RCP",
            "aguasdemanaus": "Águas de Manaus"}
MARCAS = {"breath", "laugh", "chuckle", "sigh", "gasp"}  # vocabulário curto (D34)
LIDAS = {"UEA", "UFAM"}  # siglas que a voz já lê bem; as demais vão escritas como se fala


def conferir(r):
    erros, avisos, falas_total, marcas_total = [], [], 0, 0
    nomes = set(r["vozes"])
    ordem = [PARTES.index(b["parte"]) for b in r["blocos"]]
    if ordem != sorted(ordem) or set(ordem) != {0, 1, 2}:
        erros.append("as partes devem ser abertura, notícias e despedida, nessa ordem")
    if len(descricao(r)) > LIMITE_DESCRICAO:
        erros.append(f"descrição com {len(descricao(r))} caracteres; máximo {LIMITE_DESCRICAO}")
    citadas = {nome_da_fonte(u) for b in r["blocos"] if b["parte"] == "noticias" for u in b.get("fontes", [])}
    fim = " ".join(f["texto"] for b in r["blocos"] if b["parte"] == "despedida" for f in b["falas"]).replace("g um", "g1")
    erros += [f"despedida não cita a fonte {c}" for c in sorted(citadas) if c not in fim]
    for a, b in zip(r["blocos"], r["blocos"][1:]):
        if b["passagem"] == "gancho" and a["parte"] != b["parte"]:
            erros.append(f"{b['id']}: gancho só vale dentro da mesma parte")
    for t in trechos(r):
        n = sum(len(f["texto"].split()) for x in t for f in x["falas"])
        if n > LIMITE_TRECHO:
            avisos.append(f"{t[0]['id']} a {t[-1]['id']}: {n} palavras num arquivo só; a voz pode perder o ritmo")
    for p in r["blocos"]:
        b = p["id"]
        if p["humor"] not in HUMORES or p["passagem"] not in PASSAGENS:
            erros.append(f"{b}: humor ou passagem inválidos")
        if p["parte"] == "noticias" and not (p.get("fontes") and p.get("resumo")):
            erros.append(f"{b}: notícia sem fonte ou sem resumo")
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
    usadas = [m.lower() for b in r["blocos"] for f in b["falas"] for m in PASSAGEM_FEITA.findall(f["texto"])]
    avisos += [f"passagem '{x}' usada {usadas.count(x)} vezes no episódio" for x in sorted(set(usadas)) if usadas.count(x) > 1]
    if marcas_total > falas_total / 2:
        avisos.append(f"{marcas_total} marcas em {falas_total} falas: exagero")
    return erros, avisos


def vicios(r, anteriores):
    """Frases que o ouvinte já ouviu: repetidas dentro do episódio ou nas últimas edições."""
    def frases(x):
        t = [re.sub(r"<[^>]+>|\|[^|]*\|", " ", f["texto"]).lower() for b in x["blocos"] for f in b["falas"]]
        return [" ".join(re.findall(r"\w+", s)) for f in t for s in re.split(r"[.!?]", f) if 2 <= len(re.findall(r"\w+", s)) <= 9]
    hoje, passadas = frases(r), {f for a in anteriores for f in frases(a)}
    return ([f"frase repetida no episódio: '{f}'" for f in sorted(set(hoje)) if hoje.count(f) > 1]
            + [f"frase já usada em edição recente: '{f}'" for f in sorted(set(hoje) & passadas)])


def trechos(r):
    """Agrupa os blocos em arquivos de voz: assunto ligado (gancho) fica no mesmo arquivo do anterior."""
    T = []
    for b in r["blocos"]:
        if T and b["passagem"] == "gancho" and T[-1][-1]["parte"] == b["parte"]:
            T[-1].append(b)
        else:
            T.append([b])
    return T


def montagem(r):
    """Decide os sons por regra; a IA não escolhe som. Entre dois arquivos de voz há sempre um som."""
    L, ant = [], None
    for t in trechos(r):
        b = t[0]
        if b["passagem"] == "vinheta":
            L.append("som: vinheta de abertura (a trilha dela segue baixa sob a saudação)")
        elif ant and b["parte"] == "despedida":
            L.append("som: trilha de encerramento entra e segue baixa sob a despedida, sobe no fim e some")
        elif ant:
            calma = ant["humor"] == "serio" and b["humor"] == "leve"
            L.append("som: vírgula sonora" + (", com pausa maior antes" if calma else ""))
        palavras = sum(len(f["texto"].split()) for x in t for f in x["falas"])
        L.append(f"voz: {' + '.join(x['id'] for x in t)} (um arquivo, ~{palavras / 2.5:.0f} s)")
        ant = t[-1]
    return L


def nome_da_fonte(u):
    return next((n for d, n in VEICULOS.items() if d in u), re.sub(r"https?://(www\.)?([^/]+).*", r"\2", u))


def descricao(r):
    """Texto do episódio nas plataformas. Os links vêm dos blocos, nunca são digitados."""
    L = [r["chamada"], "", "Nesta edição:"]
    for b in r["blocos"]:
        if b["parte"] == "noticias":
            L.append(f"- {b['resumo']}. " + " | ".join(f"{nome_da_fonte(u)}: {u}" for u in b["fontes"]))
    return "\n".join(L + ["", "Roteiro e vozes produzidos com inteligência artificial, a partir das fontes acima."])


def leitura(r):
    L, palavras = [f"# {r['titulo']}", "", "## Descrição do episódio", "", descricao(r), "", "## Texto", ""], 0
    for b in r["blocos"]:
        L += [f"### {b['id']} · {b['parte']} · {b['humor']}", ""]
        for f in b["falas"]:
            L += [f"**{f['quem']}:** {f['texto']}", ""]
            palavras += len(f["texto"].split())
    return "\n".join(L + ["## Montagem", ""] + [f"{n}. {x}" for n, x in enumerate(montagem(r), 1)] + ["", f"Cerca de {palavras / 150:.1f} min de fala ({palavras} palavras).", ""])


if __name__ == "__main__":
    arq = Path(sys.argv[1])
    r = json.loads(arq.read_text())
    erros, avisos = conferir(r)
    outras = sorted(p for p in arq.resolve().parent.parent.glob("*/roteiro.json") if p.parent.name < r["edicao"])[-5:]
    avisos += vicios(r, [json.loads(p.read_text()) for p in outras])
    arq.with_suffix(".md").write_text(leitura(r))
    for t, itens in (("ERRO", erros), ("aviso", avisos)):
        for i in itens:
            print(f"{t}: {i}")
    print(f"{len(erros)} erro(s), {len(avisos)} aviso(s). Leitura em {arq.with_suffix('.md')}")
    sys.exit(bool(erros))
