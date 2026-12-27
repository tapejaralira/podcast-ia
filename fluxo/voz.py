#!/usr/bin/env python3
"""Gera um arquivo de voz por trecho do roteiro, com os dois locutores juntos.

Uso: python3 fluxo/voz.py edicoes/AAAA-MM-DD/roteiro.json [--trechos N1,N3] [--vozes Leda,Charon] [--simular]
A chave não passa por aqui: na nuvem ela é acrescentada fora da máquina (segredo de rede).
Fora da nuvem, defina GEMINI_API_KEY. API: https://aistudio.google.com/docs/speech-generation
"""
import argparse, base64, hashlib, json, os, subprocess, sys, tempfile, time, wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conferir import conferir, trechos

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
MODELO = "gemini-3.8-flash-tts"
# US$ por segundo de áudio a partir de 01/01/2027, conferido em 27/12/2026 na tabela oficial; no nível gratuito é zero
PRECO_SEGUNDO = 0.0045 / 10


def pedido(trecho, vozes, modelo):
    falas = [f for b in trecho for f in b["falas"]]
    quem = list(dict.fromkeys(f["quem"] for f in falas))
    voz = {"speakers": [{"speaker": q, "voice": vozes[q]} for q in vozes]} if len(quem) > 1 else [{"voice": vozes[quem[0]]}]
    conteudo = []
    for f in falas:
        meta = {"type": "speech_metadata", "style": f["estilo"]}
        if len(quem) > 1:
            meta["speaker"] = f["quem"]
        conteudo.append({"type": "text", "text": f["texto"], "annotations": [meta]})
    return {"model": modelo, "input": [{"type": "user_input", "content": conteudo}],
            "response_format": {"type": "audio"}, "generation_config": {"speech_config": voz}}


def chamar(corpo):
    with tempfile.NamedTemporaryFile("w", suffix=".json") as arq:
        json.dump(corpo, arq)
        arq.flush()
        cmd = ["curl", "-sS", "--max-time", "300", "-w", "\n@@%{http_code}", "-H", "Content-Type: application/json", "-d", f"@{arq.name}", URL]
        if os.environ.get("GEMINI_API_KEY"):
            cmd += ["-H", "x-goog-api-key: " + os.environ["GEMINI_API_KEY"]]
        r = subprocess.run(cmd, capture_output=True, text=True)
    texto, _, cod = r.stdout.rpartition("\n@@")
    if cod != "200":
        raise RuntimeError(f"HTTP {cod or '000'}: {(texto or r.stderr)[:600]}")
    d = json.loads(texto)
    audios = [c["data"] for s in d.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "audio"]
    if not audios:
        raise RuntimeError("resposta sem áudio: " + texto[:400])
    return base64.b64decode(audios[-1]), d.get("usage", {})


def duracao(arq):
    with wave.open(str(arq)) as w:
        return w.getnframes() / w.getframerate()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("roteiro", type=Path)
    a.add_argument("--trechos", help="só os trechos que começam com estes blocos")
    a.add_argument("--vozes", help="voz da Tainá,voz do Iraí (padrão: as do roteiro)")
    a.add_argument("--modelo", default=MODELO)
    a.add_argument("--simular", action="store_true", help="mostra o que faria, sem chamar a API")
    a = a.parse_args()
    r = json.loads(a.roteiro.read_text())
    erros, _ = conferir(r)
    if erros:
        sys.exit("Roteiro com erros; rode fluxo/conferir.py:\n" + "\n".join(erros))
    vozes = dict(zip(r["vozes"], a.vozes.split(","))) if a.vozes else r["vozes"]
    pasta = a.roteiro.parent / "voz"
    pasta.mkdir(exist_ok=True)
    total = 0
    for t in trechos(r):
        nome = "+".join(b["id"] for b in t)
        if a.trechos and t[0]["id"] not in a.trechos.split(","):
            continue
        corpo = pedido(t, vozes, a.modelo)
        # mesmo texto, voz e modelo: reaproveita o arquivo e não gasta de novo
        arq = pasta / f"{nome}-{hashlib.sha256(json.dumps(corpo, sort_keys=True).encode()).hexdigest()[:8]}.wav"
        palavras = sum(len(f["texto"].split()) for b in t for f in b["falas"])
        if a.simular:
            print(f"{nome}: {palavras} palavras, ~US$ {palavras / 2.5 * PRECO_SEGUNDO:.3f} no pago")
            continue
        if arq.exists():
            print(f"{nome}: já existe, reaproveitado")
            continue
        ini = time.time()
        audio, uso = chamar(corpo)
        arq.write_bytes(audio)
        s = duracao(arq)
        total += s
        ritmo = palavras / s * 60
        print(f"{arq.name}: {s:.1f} s de áudio em {time.time() - ini:.0f} s; {ritmo:.0f} palavras/min; uso {json.dumps(uso)[:200]}")
        if not 90 < ritmo < 240:
            print(f"  AVISO: ritmo fora do normal; pode haver corte, repetição ou silêncio")
    if total:
        print(f"Total {total:.0f} s; custaria US$ {total * PRECO_SEGUNDO:.3f} no nível pago em 2027.")


if __name__ == "__main__":
    main()
