# 14 — Roteiro, som, título e descrição (proposta v3, 2026-12-27)

Exemplo real: `edicoes/2026-12-28/roteiro.json`; versão de leitura em `roteiro.md`.

## Três partes (ideia do Tap)

| Parte | Conteúdo | Blocos de voz |
|---|---|---|
| Abertura | efeméride; depois saudação e um gancho de uma frase | 2 |
| Notícias | conversas; as ligadas entre si formam uma só | 1 por conversa |
| Despedida | veículos do dia, aviso dos links na descrição, tchau | 1 |

**Regra do corte (observação do Tap):** só se corta a voz onde entra um som.

- Notícias ligadas (`gancho`) são geradas **no mesmo arquivo de voz**, como uma conversa contínua, sem emenda.
- Entre dois arquivos de voz há **sempre** um som. Nunca duas vozes coladas.
- Trecho com mais de ~450 palavras (3 min) gera aviso: a voz pode perder o ritmo.
- A troca: se um trecho sair com defeito, refaz-se o trecho todo, e não uma notícia só.

**Passagem falada (ideia do Tap, a testar):** na troca de assunto, um dos dois pode fazer a ponte antes da vírgula sonora. É opcional e varia:

- **No fim da conversa**, chamando a seguinte: "agora a gente vai pro interior, que a Tainá trouxe uma história...".
- **No começo da seguinte**, principalmente ao sair de uma séria: "deixa eu trazer uma coisa boa...".
- **Nenhuma**, só o som.

Regras: no máximo em metade das trocas; dizer algo sobre o que vem, em vez de fórmula ("vamos à próxima notícia"); não repetir a expressão no episódio nem copiar a da edição anterior; nunca no fim e no começo da mesma troca. O script avisa quando uma expressão se repete.

## Variação, para não soar programado (pedido do Tap)

`fluxo/sortear.py` define a dinâmica de cada edição antes da escrita e evita o que saiu nas anteriores:

- quem puxa cada conversa (nunca três seguidas a mesma pessoa);
- o jeito da conversa, entre oito: conta e reage, pergunta, dividida, começa pelo efeito, pelo número, dúvida, causo, relâmpago;
- o tamanho (de 2 a 8 falas) e quantas reações sobrepostas, inclusive nenhuma;
- como abre, como cumprimenta, como se despede e onde há passagem falada.

**É direção, não regra: se a notícia pedir outra coisa, a notícia ganha.** Informar certo vem antes de variar (D12). Notícia séria não recebe causo nem relâmpago.

`fluxo/conferir.py` avisa quando uma frase curta se repete no episódio ou já saiu nas últimas cinco edições (o "que massa, né?" da versão antiga).

Simulação de 60 edições com 5 conversas: 60 combinações diferentes, nenhuma repetindo na mesma posição o jeito do dia anterior. Isso mostra variedade de estrutura; se soa espontâneo, só ouvindo vários dias seguidos.

## Um arquivo, três resultados

O Claude escreve `roteiro.json` uma vez, já com título, chamada e um resumo por notícia. Dele saem a voz, a montagem e a descrição. Tudo fecha junto, antes do áudio (D40).

- **Bloco:** `id`, `parte`, `passagem`, `humor`, `resumo`, `fontes`, `falas`.
- **Fala:** `quem`, `estilo` (não é lido) e `texto`. `|reação|` é o outro falando por cima; `<breath>`, `<laugh>`, `<chuckle>`, `<sigh>`, `<gasp>` são marcas de expressão. Formato compatível com a [API do Gemini](https://aistudio.google.com/docs/speech-generation).

## Os sons são escolhidos por regra, não pela IA

O Claude só informa a `passagem`; o script decide o som.

| Situação | Som |
|---|---|
| Efeméride | voz seca, sem trilha |
| Depois da efeméride | vinheta de abertura; a trilha segue baixa sob a saudação e some; vírgula sonora e 1ª notícia |
| Notícias ligadas (`gancho`) | nenhum: é a mesma gravação |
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
2. Roteiro: `fluxo/sortear.py` dá a dinâmica (feito); Claude escolhe e escreve.
3. Conferência, descrição e lista de montagem: `fluxo/conferir.py` (feito) + segunda leitura dos fatos pelo Claude.
4. Voz: um arquivo por trecho (a fazer).
5. Montagem com ffmpeg (a fazer).

## Limites conhecidos

- A captura às vezes deixa passar crime e às vezes corta demais; o descartado fica listado em `captura.json`.
- O feed do g1 alcança cerca de 47 h. Na edição de segunda pode faltar um pedaço da madrugada de sábado; o programa avisa.
- As reações entre barras ainda não foram ouvidas em português.
- Só existe a vírgula sonora.
