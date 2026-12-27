# 14 — Roteiro pensado para o áudio (proposta, 2026-12-27)

**Ideia central:** o roteiro não é um texto corrido, é uma **lista de partes na ordem em que tocam**. Cada parte é um **bloco de conversa** (vira um arquivo de voz) ou um **som** (vinheta pronta). A montagem só segue a lista.

Exemplo real: `edicoes/2026-12-28/roteiro.json` e a versão de leitura `roteiro.md`.

## O arquivo `roteiro.json`

- `titulo`: data + três assuntos, com o lugar (busca da Apple).
- `vozes`: qual voz é a Tainá e qual é o Iraí.
- `sequencia`: lista de partes.
  - **som**: `abertura`, `virgula` ou `encerramento`.
  - **bloco**: `id`, `humor` (serio, neutro, leve), `fontes` e `falas`.
  - **fala**: `quem`, `estilo` (como dizer; não é lido em voz alta) e `texto` (exatamente o que é dito).

Dentro do `texto`: `|reação|` é o outro locutor falando por cima; `<breath>`, `<laugh>`, `<chuckle>`, `<sigh>`, `<gasp>` são marcas de expressão.

O formato corresponde ao que a API do Gemini recebe (`speaker`, `style`, texto): [documentação](https://aistudio.google.com/docs/speech-generation).

## Do roteiro ao mp3

| Etapa | O que faz | Quem |
|---|---|---|
| 1. Captura | `fluxo/capturar.py` gera a lista de assuntos | script (feito) |
| 2. Roteiro | escolhe, confirma na fonte e escreve | Claude |
| 3. Conferência | `fluxo/conferir.py` acha o que soaria errado; segunda leitura dos fatos | script (feito) + Claude |
| 4. Voz | um arquivo por bloco, com os dois locutores juntos | script + API (a fazer) |
| 5. Montagem | junta blocos e sons, iguala volume, grava mp3 | script com ffmpeg (a fazer) |

**Por que um arquivo por bloco:** a conversa fica natural lá dentro, cada bloco tem duração conhecida para encaixar vinheta e trilha, e se um sair com defeito só ele é gerado de novo.

## Edição em três degraus

1. Voz + abertura, vírgula sonora e encerramento, com volume igualado.
2. Uma trilha única e baixa sob a abertura e a despedida, que some nas notícias.
3. Só se fizer falta: trilha também nas notícias. Sem escolha de música por humor (D10).

## Limites conhecidos

- A captura às vezes deixa passar crime sem palavra óbvia no título e às vezes corta demais. O descartado fica listado em `captura.json`; a decisão final é do Claude, pelas regras do arquivo 13.
- O feed do g1 alcança cerca de 47 h. Na edição de segunda pode faltar um pedaço da madrugada de sábado; o programa avisa.
- As reações entre barras ainda não foram ouvidas em português.
- Falta material: vinheta de abertura e encerramento (só existe `virgula_sonora.mp3`).
