#!/usr/bin/env python3
"""Sorteia a dinâmica do episódio, para ele não soar igual todo dia.

Uso: python3 fluxo/sortear.py AAAA-MM-DD neutro serio leve     (humor de cada conversa, na ordem)
É direção, não regra: se a notícia pedir outra coisa, a notícia ganha.
"""
import json, random, sys
from pathlib import Path

EDICOES = Path(__file__).resolve().parent.parent / "edicoes"
DUPLA = ["Tainá", "Iraí"]
JEITOS = {  # nome: (como é, humores em que cabe)
    "conta-reage": ("um conta quase tudo, o outro só pontua", "serio neutro leve"),
    "pergunta": ("quem não sabe vai perguntando o que o ouvinte perguntaria", "serio neutro leve"),
    "dividida": ("os dois sabem partes diferentes e vão completando", "serio neutro leve"),
    "comeca-pelo-efeito": ("abre pelo que muda na vida do ouvinte; o fato vem depois", "serio neutro"),
    "comeca-pelo-numero": ("abre com um número ou detalhe que surpreende e explica", "serio neutro leve"),
    "duvida": ("um levanta a dúvida que a matéria não responde; o outro diz o que se sabe", "serio neutro"),
    "causo": ("conta como história, com começo, meio e fim", "leve neutro"),
    "relampago": ("curta: duas ou três falas e pronto", "neutro leve"),
}
ABERTURAS = ["efeméride contada como história", "efeméride em pergunta para o outro", "um tenta adivinhar e o outro conta",
             "direto no fato, sem suspense", "efeméride ligada a algo de hoje em Manaus"]
SAUDACOES = ["os dois se apresentam", "um apresenta os dois", "nome do programa primeiro, nomes depois", "um chama o outro pelo nome"]
DESPEDIDAS = ["um cita as fontes, o outro se despede", "divide as fontes entre os dois", "recado útil do dia e depois as fontes",
              "volta a algo dito no episódio e se despede"]
PASSAGENS = ["só o som", "só o som", "chamada no fim da conversa anterior", "ponte no começo desta"]


def anteriores(edicao, n=5):
    d = sorted(p for p in EDICOES.glob("*/dinamica.json") if p.parent.name < edicao)[-n:]
    return [json.loads(p.read_text()) for p in d]


def sortear(edicao, humores):
    rnd, antes = random.Random(edicao), anteriores(edicao)

    def novo(opcoes, usadas):
        """Prefere o que não apareceu nas últimas edições."""
        frescas = [o for o in opcoes if o not in usadas]
        return rnd.choice(frescas or opcoes)

    recentes = lambda k, n=3: [a[k] for a in antes[-n:]]
    conversas, jeitos, puxou = [], [], []
    for n, h in enumerate(humores):
        ontem = [a["conversas"][n]["jeito"] for a in antes[-2:] if n < len(a["conversas"])]
        cabem = [j for j, (_, hs) in JEITOS.items() if h in hs.split()]
        j = novo(cabem, jeitos[-3:] + ontem)
        # no máximo duas seguidas com a mesma pessoa puxando
        q = rnd.choice(DUPLA) if len(set(puxou[-2:])) != 1 or len(puxou) < 2 else next(x for x in DUPLA if x != puxou[-1])
        jeitos.append(j)
        puxou.append(q)
        falas = rnd.choice([2, 3]) if j == "relampago" else rnd.randint(4, 8)
        conversas.append(dict(humor=h, puxa=q, jeito=j, como=JEITOS[j][0], falas=falas, reacoes_sobrepostas=rnd.randint(0, max(1, falas // 2)),
                              passagem="-" if n == 0 else rnd.choice(PASSAGENS)))
    faladas = [c for c in conversas if c["passagem"] not in ("-", "só o som")]
    while len(faladas) > max(1, len(humores) // 2):  # passagem falada em no máximo metade das trocas
        faladas.pop(rnd.randrange(len(faladas)))["passagem"] = "só o som"
    return dict(edicao=edicao, abertura=dict(jeito=novo(ABERTURAS, recentes("ab")), puxa=rnd.choice(DUPLA)),
                saudacao=novo(SAUDACOES, recentes("sa", 2)), conversas=conversas,
                despedida=dict(jeito=novo(DESPEDIDAS, recentes("de", 2)), puxa=rnd.choice(DUPLA)))


def main():
    if len(sys.argv) < 3 or set(sys.argv[2:]) - {"serio", "neutro", "leve"}:
        sys.exit(__doc__)
    d = sortear(sys.argv[1], sys.argv[2:])
    d.update(ab=d["abertura"]["jeito"], sa=d["saudacao"], de=d["despedida"]["jeito"])
    p = EDICOES / sys.argv[1]
    p.mkdir(parents=True, exist_ok=True)
    (p / "dinamica.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    print(f"Abertura: {d['ab']} ({d['abertura']['puxa']} puxa) · Saudação: {d['sa']}")
    for n, c in enumerate(d["conversas"], 1):
        print(f"{n}. {c['humor']:6} {c['puxa']} puxa · {c['como']} · {c['falas']} falas, {c['reacoes_sobrepostas']} reações · entrada: {c['passagem']}")
    print(f"Despedida: {d['de']} ({d['despedida']['puxa']} puxa)")


if __name__ == "__main__":
    main()
