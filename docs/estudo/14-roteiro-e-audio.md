# 14 — Roteiro, som, título e descrição (proposta v2, 2026-12-27)

Exemplo real: `edicoes/2026-12-28/roteiro.json`; versão de leitura em `roteiro.md`.

## Três partes (ideia do Tap)

| Parte | Conteúdo | Blocos de voz |
|---|---|---|
| Abertura | efeméride; depois saudação e um gancho de uma frase | 2 |
| Notícias | cada notícia, ou duas ligadas, é uma conversa | 1 por notícia |
| Despedida | veículos do dia, aviso dos links na descrição, tchau | 1 |

**Diferença em relação à ideia original:** as notícias são uma parte do programa, mas não um único arquivo de voz. Separadas, dá para pôr som entre elas e refazer só a que sair com defeito. A troca: a conversa recomeça a cada bloco. Por isso a primeira fala de cada notícia puxa o assunto anterior quando há ligação.

## Um arquivo, três resultados

O Claude escreve `roteiro.json` uma vez, já com título, chamada e um resumo por notícia. Dele saem a voz, a montagem e a descrição. Tudo fecha junto, antes do áudio (D40).

- **Bloco:** `id`, `parte`, `passagem`, `humor`, `resumo`, `fontes`, `falas`.
- **Fala:** `quem`, `estilo` (não é lido) e `texto`. `|reação|` é o outro falando por cima; `<breath>`, `<laugh>`, `<chuckle>`, `<sigh>`, `<gasp>` são marcas de expressão. Formato compatível com a [API do Gemini](https://aistudio.google.com/docs/speech-generation).

## Os sons são escolhidos por regra, não pela IA

O Claude só informa a `passagem`; o script decide o som.

| Situação | Som |
|---|---|
| Efeméride | voz seca, sem trilha |
| Depois da efeméride | vinheta de abertura; a trilha segue baixa sob a saudação e some antes da 1ª notícia |
| Notícias ligadas (`gancho`) | nada: pausa de 0,4 s |
| Troca de assunto (`corte`) | vírgula sonora |
| De séria para leve | pausa maior, depois a vírgula |
| Notícias | sem trilha |
| Despedida | trilha entra baixa, sobe no fim e some |

Sons necessários: vinheta de abertura com trilha que possa seguir por baixo, vírgula sonora, trilha de encerramento. A trilha baixa sozinha quando alguém fala. As marcas `|...|` são de voz, não de som.

## Título e descrição

- **Título:** data + dois ou três assuntos com o lugar.
- **Descrição:** chamada, uma linha por notícia com o link da fonte, aviso de uso de IA. Até 4.000 caracteres ([Podnews](https://podnews.net/article/html-episode-notes-in-podcast-rss)). Os links são copiados dos blocos pelo script, nunca digitados pela IA.
- **`conferir.py` barra:** notícia sem fonte ou sem resumo, veículo usado que a despedida não citou, descrição longa demais, partes fora de ordem, e o que a voz leria errado.

## Do roteiro ao episódio

1. Captura: `fluxo/capturar.py` (feito).
2. Roteiro: Claude.
3. Conferência, descrição e lista de montagem: `fluxo/conferir.py` (feito) + segunda leitura dos fatos pelo Claude.
4. Voz: um arquivo por bloco (a fazer).
5. Montagem com ffmpeg (a fazer).

## Limites conhecidos

- A captura às vezes deixa passar crime e às vezes corta demais; o descartado fica listado em `captura.json`.
- O feed do g1 alcança cerca de 47 h. Na edição de segunda pode faltar um pedaço da madrugada de sábado; o programa avisa.
- As reações entre barras ainda não foram ouvidas em português.
- Só existe a vírgula sonora.
