# 12 — Fluxo na nuvem com Claude Code (proposta, 2026-12-27)

**Pedido do Tap:** rodar tudo na nuvem, automático, usando a assinatura do Claude; pagar extra só pela voz, se preciso.

## Conclusão

Viável em princípio. Peça central: **tarefa agendada do Claude Code na nuvem**. O PC fica desligado. O `claude -p` no Windows (sugestão do Gemini) vira plano B: gasta os mesmos limites da assinatura e exige o PC ligado.

## O que foi verificado

| Ponto | Resultado | Fonte |
|---|---|---|
| Tarefa agendada roda com o PC desligado | sim; planos Pro, Max, Ultra, Team, Enterprise; **prévia de pesquisa, pode mudar** | [docs](https://code.claude.com/docs/en/routines) |
| Custo | consome os limites da assinatura, sem cobrança separada pela máquina | [docs](https://code.claude.com/docs/en/claude-code-on-the-web) |
| Limite diário de execuções | não achado na doc atual; o anúncio de lançamento falava em 5/dia no Pro e 15 no Max | busca; a confirmar |
| `claude -p` com login do plano | ainda usa os limites da assinatura | [suporte, 30/10/2026](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) |
| Chave do Gemini | fica fora da máquina ("network secret"), nunca no repositório | [docs](https://code.claude.com/docs/en/cloud-environments) |
| API do Gemini alcançável daqui | **sim** (respondeu HTTP, sem liberar nada); geração de voz ainda não testada | teste em 27/12 |
| ffmpeg e Python na máquina | sim | teste em 27/12 |
| g1 Amazonas (RSS) | **funciona**: 100 itens com data, 73 nas últimas 24 h | T1 em 27/12, rede liberada pelo Tap |
| Portal do Holanda | **abre**; os horários vêm em UTC (4 h à frente de Manaus), basta converter | T1 em 27/12 |
| A Crítica | **abre**; em /manaus a mais recente era de 24/12 | T1 em 27/12 |
| D24am | **recusa** (HTTP 403) e o robots.txt proíbe os robôs do Claude. **Fica fora** | T1 em 27/12 |
| Leitura do g1 pela ferramenta WebFetch | recusada ("unable to fetch from g1.globo.com"), motivo diferente dos demais; liberar a rede pode não resolver | teste em 27/12 |
| Busca do Claude por notícias de Manaus | útil, mas irregular: achou notícia do dia e misturou itens de 45, 115 e 790 dias | teste em 27/12 |

## Fluxo proposto

1. **23h (Manaus), na véspera:** tarefa agendada começa; publicação às 5h (ver 13).
2. **Coleta (script):** RSS e páginas dos portais, `visto_em`, duplicatas, data (D32). Item sem data confirmada não entra como "de hoje".
3. **Complemento (busca do Claude):** só para lacunas; exige URL e data confirmadas.
4. **Seleção e roteiro (Claude, assinatura):** briefing com fatos e fontes, depois diálogo por bloco (D11, D12, D35).
5. **Checagem:** script confere números, nomes e datas; Claude relê contra o briefing. Na fase inicial, o Tap aprova o texto aqui. Depois deste passo nada mais muda (D40).
6. **Voz (script + API Gemini):** cada bloco inteiro, com os dois locutores, em uma chamada.
7. **Montagem (script + ffmpeg).**
8. **Entrega:** mp3, roteiro e descrição no Google Drive; aviso ao Tap.
9. **Publicação:** manual no Spotify no começo; feed próprio depois.

O Google Apps Script não é necessário nesta versão.

## Voz: verificado na documentação oficial (27/12/2026)

Fontes: [preços](https://aistudio.google.com/docs/pricing), [geração de fala](https://aistudio.google.com/docs/speech-generation), [limites](https://aistudio.google.com/docs/rate-limits).

- **Nível gratuito existe na API** para `gemini-3.8-flash-tts` e `gemini-3.8-flash-lite-tts`. No gratuito, o conteúdo pode ser usado para melhorar os produtos da Google.
- A cota gratuita diária não está publicada nas páginas lidas; aparece no painel da conta. Conferir se cabe um episódio.
- **Dois locutores numa única chamada**: sim, com vozes prontas. Português: suportado.

| Modelo (pago) | Até 31/12/2026 | A partir de 01/01/2027 | 10 min em 2027 | 22 episódios/mês em 2027 |
|---|---|---|---|---|
| 3.8 Flash TTS | US$ 0,00225 por 10 s | US$ 0,0045 por 10 s | US$ 0,27 | ~US$ 6 |
| 3.8 Flash-Lite TTS | US$ 0,0015 por 10 s | US$ 0,003 por 10 s | US$ 0,18 | ~US$ 4 |

**Achado para o diálogo:** colocar a reação do ouvinte entre barras, `|aham|`, dentro da fala do outro, gera interjeição sobreposta. A documentação também recomenda escrever hesitações naturais e enxugar as instruções de estilo. É a resposta mais direta ao problema do Teste 7. Ver Teste 9.

**Sotaque:** a recomendação é escolher uma voz regional da biblioteca estendida, e não pedir sotaque no estilo. No print do Tap, essa biblioteca pedia chave paga.

## Riscos

- Tarefa agendada é prévia de pesquisa. Manter coleta, voz e montagem em scripts comuns permite trocar só o agendador.
- Limites da assinatura são compartilhados com o uso normal. Medir o consumo de um episódio.
- Fontes podem bloquear IPs de nuvem ou acesso automatizado; respeitar os termos e preferir RSS.
- Sem revisão humana, erro factual vai ao ar. Começar com aprovação do Tap (D21).

## Diferenças entre o texto novo e decisões anteriores

| Tema | Antes | Texto novo |
|---|---|---|
| Onde roda | PC primeiro (D25) | nuvem já |
| Cold open | fora do Nível 0 (D08) | efeméride na abertura |
| Policial | evitar (D13) | operações de impacto público, sem violência |
| Locutores | dois | um agora, dois no futuro |
| Horário | ~6h30 (D31) | 7h30 |

## Ordem de testes

1. ~~Portais respondem a partir da nuvem (T1).~~ Feito em 27/12: g1, Holanda e A Crítica sim; D24am não.
2. Uma chamada à API de voz com dois locutores (Testes 8 e 9).
3. Um episódio completo sob comando, medindo consumo e custo.
4. Só então agendar.

## Publicação sem intervenção (pesquisa de 27/12/2026)

- **No feed atual (Spotify for Creators), não.** Não achei API pública de envio; há um [pedido de usuários](https://community.spotify.com/forum/en/discussion/7563093/public-creator-api-mcp-server-for-spotify-for-creators-publish-episodes-manage-shows-read-analy) para que ela exista. Só envio manual pelo site ou app, ou ferramenta não oficial que imita cliques, que descartamos por ser frágil.
- **Caminho proposto (D41): feed próprio.** O fluxo grava o mp3 e atualiza o `feed.xml`; Spotify e os demais leem o feed sozinhos.
- **Sem perder o programa atual:** o Spotify oferece [redirecionamento do feed](https://support.spotify.com/us/creators/article/switching-away-from-spotify-for-creators-with-a-301-redirect/) para o novo endereço. É feito pelo site, pode levar até 7 dias, e a conta antiga deve ficar ao menos uma semana depois disso. Vídeos não migram.
- **Onde guardar os mp3:** Cloudflare R2: 10 GB grátis por mês e sem cobrança de tráfego ([preços oficiais](https://developers.cloudflare.com/r2/pricing/)). A ~10 MB por episódio, seriam uns mil episódios.
- **Requisito:** a hospedagem precisa aceitar download parcial (byte-range), exigido pela Apple.
- **Ordem:** feed novo com um episódio de teste → conferir nos aplicativos → só então redirecionar o antigo. Até lá, publicação manual.

Fontes lidas por resultado de busca, não na página completa.

### Cadastro do feed nas plataformas (uma vez só)

| Plataforma | Como | Observação |
|---|---|---|
| Spotify | Spotify for Creators, programa hospedado em outro lugar; código enviado ao [e-mail do feed](https://support.spotify.com/us/creators/article/adding-your-email-address-to-your-rss-feed/) | se usar o redirecionamento, o programa atual é mantido |
| Apple Podcasts | [Podcasts Connect, "Add a show with an RSS feed"](https://podcasters.apple.com/support/submit-a-show) | capa de 1400 a 3000 px; servidor com HEAD e byte-range |
| YouTube | [Studio, Novo podcast, Enviar feed RSS](https://support.google.com/youtube/answer/13525207) | [disponível no Brasil](https://support.google.com/youtube/answer/14106258); gera vídeo com a capa; os primeiros entram como privados |

**Unir ou recomeçar:** recomendado manter o programa atual por redirecionamento e deixar os 9 episódios antigos fora do feed novo. Testar antes que eles somem como esperado. Alternativa: programa novo do zero.

**Endereço próprio:** usar um domínio nosso no feed, para trocar de hospedagem sem recadastrar nada.

