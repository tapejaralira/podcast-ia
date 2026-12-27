#!/usr/bin/env python3
"""Captura as notícias novas de cada fonte e entrega uma lista limpa para o roteiro.

Uso: python3 fluxo/capturar.py [--edicao AAAA-MM-DD] [--horas N] [--sem-estado]
Só biblioteca padrão + curl. Regras: docs/estudo/13-linha-editorial.md.
"""
import argparse, concurrent.futures as cf, html, json, re, subprocess, sys, unicodedata
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ESTADO = RAIZ / "fluxo" / "estado.json"
MANAUS = timezone(timedelta(hours=-4))
SOBREPOSICAO = timedelta(hours=3)
MESES = {m: i + 1 for i, m in enumerate("jan fev mar abr mai jun jul ago set out nov dez".split())}

# tipo: feed (texto no feed ou na página) | pagina (lista de links numa página)
FONTES = {
    "g1": dict(nome="g1 Amazonas", tipo="feed", url="https://g1.globo.com/rss/g1/am/amazonas/", local=True, paginas=1),
    "holanda": dict(nome="Portal do Holanda", tipo="pagina", url="https://www.portaldoholanda.com.br/amazonas",
                    links=r"/amazonas/[a-z0-9-]{20,}", local=True, paginas=3, pag="?page={}"),
    "acritica": dict(nome="A Crítica", tipo="feed", url="https://www.acritica.com/feed/", paginas=14, pag="?paged={}"),
    "marcos": dict(nome="Portal do Marcos Santos", tipo="pagina", url="https://www.portalmarcossantos.com.br/",
                   links=r"/20\d\d/\d\d/\d\d/", paginas=1),
    "capital": dict(nome="Diário da Capital", tipo="pagina", url="https://diariodacapital.com/", links=r"/materias/", paginas=1),
    "prefeitura": dict(nome="Prefeitura de Manaus", tipo="feed", url="https://www.manaus.am.gov.br/feed/", local=True, paginas=1),
    "agencia": dict(nome="Agência Amazonas", tipo="pagina", url="https://www.agenciaamazonas.am.gov.br/",
                    links=r"/noticias/[a-z0-9-]{15,}", local=True, paginas=1),
    "fvs": dict(nome="FVS-RCP", tipo="pagina", url="https://www.fvs.am.gov.br/", links=r"/detalhe_noticia/", local=True, paginas=1),
    "aguas": dict(nome="Águas de Manaus", tipo="feed", url="https://www.aguasdemanaus.com.br/feed/", local=True, paginas=1),
    "atual": dict(nome="Amazonas Atual", tipo="feed", url="https://amazonasatual.com.br/feed/", paginas=4, pag="?paged={}", pauta=True),
}

LOCAL = re.compile(r"\b(amazonas|amazonens\w+|manaus|manauar\w+|zona franca|rio negro|solimoes|br-319|parintins|itacoatiara|"
                   r"manacapuru|coari|tefe|tabatinga|maues|humaita|iranduba|labrea|autazes|borba|eirunepe|presidente figueiredo|"
                   r"sao gabriel da cachoeira|rio preto da eva|novo airao|careiro|manicore|barcelos|anori|codajas|itapiranga|barreirinha|"
                   r"urucurituba|carauari|benjamin constant|boca do acre|apui|jutai|fonte boa|nova olinda|tre-am|tjam|tce-am|mp-am|"
                   r"mpam|aleam|ufam|uea|caprichoso|garantido)\b")
VIOLENCIA = re.compile(r"\b(mort[oa]s? (?:a|por|pel[oa]|em)|matou|mata (?!atlantica|ciliar)(?:homem|mulher|jovem|adolescente|crianca|ex|pai|filh\w)|assassin\w+|homicidio\w*|feminicidio\w*|estupr\w+|cadaver|corpo de|"
                       r"cranio|esfaque\w+|facadas?|golpes de|baleado\w*|a tiros|tiros|tiroteio|abus\w+ sexua\w+|importunar|"
                       r"espanca\w+|esquartej\w+|decapita\w+|latrocinio|execut\w+ a|morre\w* (?:ao|apos|em|atropelad\w)|acidente com morte)\b")
VIDEO = re.compile(r"(veja|assista|confira|vej?am)[^.]{0,18}\b(video|fotos|imagens)\b|^(video|fotos):", re.I)
VAZIAS = set("a o e de da do das dos em no na nos nas para por com que um uma ao aos as os se sua seu apos sobre mais "
             "ate entre diz veja tem ser sao manaus amazonas am nesta neste desta deste".split())


def sem_acento(t):
    return unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()


def baixar(url):
    r = subprocess.run(["curl", "-sSL", "--max-time", "25", "-w", "\n@@%{http_code}", url], capture_output=True)
    corpo, _, cod = r.stdout.decode("utf-8", "ignore").rpartition("\n@@")
    if cod != "200":
        raise RuntimeError(f"HTTP {cod or '000'} {r.stderr.decode('utf-8', 'ignore').strip()[-120:]}".strip())
    return corpo


def limpar(t):
    t = re.sub(r"<!\[CDATA\[|\]\]>", "", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(t)))
    return re.sub(r"\s+", " ", t).strip()


def url_limpa(u):
    return re.sub(r"[?#].*$", "", html.unescape(u)).rstrip("/")


def tag(x, nome):
    m = re.search(rf"<{nome}[^>]*>(.*?)</{nome}>", x, re.S)
    return m[1].strip() if m else ""


def data_iso(t):
    d = datetime.fromisoformat(t.strip().replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=MANAUS)


def data_da_pagina(h):
    for p in (r'"datePublished"\s*:\s*"([^"]+)"', r'published_time"\s+content="([^"]+)"',
              r'<time[^>]+datetime="(\d{4}-\d\d-\d\dT[^"]+)"'):
        m = re.search(p, h)
        if m:
            try:
                return data_iso(m[1])
            except ValueError:
                pass
    m = re.search(r"(\d{1,2}) de ([A-Za-zç]{3})[a-zç]* de (20\d\d)\D{1,6}(\d{1,2}):(\d\d)", h)
    if m and m[2].lower() in MESES:
        return datetime(int(m[3]), MESES[m[2].lower()], int(m[1]), int(m[4]), int(m[5]), tzinfo=MANAUS)
    return None


def texto_da_pagina(h):
    h = re.sub(r"<(script|style|nav|footer|header|aside|form)\b.*?</\1>", " ", h, flags=re.S)
    partes, vistos = [], set()
    for p in re.findall(r"<(?:p|li|h2|h3)(?:\s[^>]*)?>(.*?)</(?:p|li|h2|h3)>", h, re.S):
        p = limpar(p)
        if len(p) > 45 and p not in vistos:
            vistos.add(p)
            partes.append(p)
    return "\n".join(partes)


def titulo_da_pagina(h):
    m = re.search(r'property="og:title"\s+content="([^"]+)"', h) or re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    return re.sub(r"(\s+[-|–]\s*(Amazonas|Manaus|Portal do Holanda|A Crítica|Prefeitura.*|Portal.*|Diário.*|Agência.*))+$", "", limpar(m[1])) if m else ""


def ler_feed(f, desde):
    itens = []
    for n in range(1, f["paginas"] + 1):
        x = baixar(f["url"] if n == 1 else f["url"] + f["pag"].format(n))
        lote = re.findall(r"<item>(.*?)</item>", x, re.S)
        velho = False
        for i in lote:
            try:
                d = parsedate_to_datetime(tag(i, "pubDate"))
                d = d if d.tzinfo else d.replace(tzinfo=timezone.utc)
            except (ValueError, TypeError):
                d = None
            velho |= bool(d and d < desde)
            itens.append(dict(titulo=limpar(tag(i, "title")), url=url_limpa(limpar(tag(i, "link"))), data=d,
                              texto=limpar(tag(i, "content:encoded") or tag(i, "description"))))
        if velho or not lote:
            break
    return itens


def ler_pagina(f, desde):
    base, urls = re.match(r"https?://[^/]+", f["url"])[0], []
    for n in range(1, f["paginas"] + 1):
        for u in re.findall(r'href="([^"#]+)"', baixar(f["url"] if n == 1 else f["url"] + f["pag"].format(n))):
            u = url_limpa(base + u if u.startswith("/") else u)
            if u.startswith(base) and re.search(f["links"], u + "/") and u not in urls:
                urls.append(u)
    if not urls:
        raise RuntimeError("nenhum link reconhecido: o layout da página pode ter mudado")
    return [dict(titulo="", url=u, data=None, texto="") for u in urls]


def capturar_fonte(cod, est, agora, horas):
    f, e = FONTES[cod], est["fontes"].get(cod, {})
    desde = agora - timedelta(hours=horas) if horas or not e.get("ultima") else data_iso(e["ultima"]) - SOBREPOSICAO
    itens = (ler_feed if f["tipo"] == "feed" else ler_pagina)(f, desde)
    novos, falhas = [], []
    for i in itens:
        if i["url"] in est["vistos"] or (i["data"] and i["data"] < desde):
            continue
        m = re.search(r"/(20\d\d)/(\d\d)/(\d\d)/", i["url"] + "/")
        if not i["data"] and m and datetime(*map(int, m.groups()), 23, 59, tzinfo=MANAUS) < desde:
            continue
        if not f.get("pauta") and len(i["texto"]) < 600:
            try:
                h = baixar(i["url"])
            except RuntimeError as erro:
                falhas.append(f"{i['url']}: {erro}")
                continue
            i["titulo"] = i["titulo"] or titulo_da_pagina(h)
            i["data"] = i["data"] or data_da_pagina(h)
            t = texto_da_pagina(h)
            i["texto"] = t if len(t) > len(i["texto"]) else i["texto"]
            if i["data"] and i["data"] < desde:
                est["vistos"][i["url"]] = agora.isoformat(timespec="seconds")
                continue
        i["fonte"] = cod
        novos.append(i)
    datas = [i["data"] for i in itens if i["data"]]
    if f["tipo"] == "feed" and datas and min(datas) > desde + timedelta(minutes=30) and len(itens) >= 100:
        falhas.append(f"possível lacuna: o feed só alcança {min(datas).astimezone(MANAUS):%d/%m %H:%M}")
    return novos, falhas, desde


def classificar(i):
    """Devolve (motivo de descarte ou None, marcas). Na dúvida, marca e deixa passar."""
    f, t = FONTES[i["fonte"]], sem_acento(i["titulo"])
    corpo, marcas = sem_acento(i["texto"]), []
    if "previsao do tempo" in t and "manaus" not in t:
        return "previsão do tempo de outra cidade", marcas
    if not f.get("local") and not LOCAL.search(t) and len(LOCAL.findall(corpo)) < (1 if f.get("pauta") else 2):
        return "sem ligação com o Amazonas", marcas
    if VIOLENCIA.search(t):
        return "violência ou morte", marcas
    if VIDEO.search(t):
        if len(i["texto"]) < 700:
            return "depende de vídeo ou foto", marcas
        marcas.append("cita vídeo")
    if f.get("pauta"):
        marcas.append("só pauta: confirmar em outra fonte")
    if not i["data"]:
        marcas.append("sem data")
    return None, marcas


def palavras(i):
    return {p for p in re.findall(r"[a-z0-9]{3,}", sem_acento(i["titulo"])) if p not in VAZIAS}


def agrupar(itens):
    grupos = []
    for i in itens:
        p = palavras(i)
        for g in grupos:
            q = palavras(g[0])
            comum = len(p & q)
            if comum >= 3 and comum / max(1, min(len(p), len(q))) >= 0.5:
                g.append(i)
                break
        else:
            grupos.append([i])
    return grupos


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--edicao", help="data de publicação (padrão: amanhã, em Manaus)")
    a.add_argument("--horas", type=float, help="ignora a marca d'água e volta N horas")
    a.add_argument("--sem-estado", action="store_true", help="teste: não lê nem grava o estado")
    a = a.parse_args()
    agora = datetime.now(MANAUS)
    edicao = a.edicao or (agora + timedelta(days=1)).date().isoformat()
    est = dict(fontes={}, vistos={})
    if ESTADO.exists() and not a.sem_estado:
        est = json.loads(ESTADO.read_text())
    horas = a.horas or (None if est["fontes"] else 24)

    itens, relatorio = [], {}
    with cf.ThreadPoolExecutor(6) as ex:
        fut = {ex.submit(capturar_fonte, c, est, agora, horas): c for c in FONTES}
        for x in cf.as_completed(fut):
            c = fut[x]
            try:
                novos, falhas, desde = x.result()
                itens += novos
                relatorio[c] = dict(ok=True, novos=len(novos), desde=desde.isoformat(timespec="minutes"), falhas=falhas)
                est["fontes"][c] = dict(ultima=agora.isoformat(timespec="seconds"))
            except Exception as erro:  # uma fonte fora do ar não derruba a edição
                relatorio[c] = dict(ok=False, erro=str(erro)[:200])

    itens.sort(key=lambda i: i["data"] or agora, reverse=True)
    aceitos, fora = [], []
    for i in itens:
        motivo, i["marcas"] = classificar(i)
        fora.append((motivo, i)) if motivo else aceitos.append(i)
        est["vistos"][i["url"]] = agora.isoformat(timespec="seconds")
    grupos = agrupar(aceitos)

    def ficha(i):
        return dict(fonte=FONTES[i["fonte"]]["nome"], titulo=i["titulo"], url=i["url"],
                    data=i["data"].astimezone(MANAUS).isoformat(timespec="minutes") if i["data"] else None, marcas=i["marcas"])
    pasta = RAIZ / "edicoes" / edicao
    pasta.mkdir(parents=True, exist_ok=True)
    saida = [dict(id=f"N{n:03}", materias=[ficha(i) for i in g]) for n, g in enumerate(grupos, 1)]
    (pasta / "captura.json").write_text(json.dumps(dict(
        edicao=edicao, capturado_em=agora.isoformat(timespec="seconds"), fontes=relatorio, assuntos=saida,
        descartadas=[dict(motivo=m, **ficha(i)) for m, i in fora]), ensure_ascii=False, indent=1))
    # Texto integral: fica só na máquina (.gitignore), porque o repositório é público.
    (pasta / "textos.json").write_text(json.dumps(
        {f"N{n:03}": [dict(url=i["url"], texto=i["texto"]) for i in g] for n, g in enumerate(grupos, 1)}, ensure_ascii=False, indent=1))
    if not a.sem_estado:
        limite = (agora - timedelta(days=30)).isoformat()
        est["vistos"] = {u: d for u, d in est["vistos"].items() if d > limite}
        ESTADO.write_text(json.dumps(est, ensure_ascii=False, indent=1, sort_keys=True))

    ruins = [c for c, r in relatorio.items() if not r["ok"]]
    print(f"Edição {edicao}: {len(itens)} matérias novas, {len(grupos)} assuntos, {len(fora)} descartadas.")
    for c, r in relatorio.items():
        print(f"  {FONTES[c]['nome']}: " + (f"{r['novos']} novas" + (f", {len(r['falhas'])} aviso(s): {r['falhas'][0][:110]}" if r["falhas"] else "") if r["ok"] else "FALHOU: " + r["erro"]))
    if len(ruins) > len(FONTES) / 2 or not grupos:
        sys.exit("Captura insuficiente: mais da metade das fontes falhou ou nada foi encontrado.")


if __name__ == "__main__":
    main()
