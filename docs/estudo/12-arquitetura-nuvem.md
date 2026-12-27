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
| Portais de notícia | **bloqueados pela rede do ambiente** | teste em 27/12 |
| Leitura do g1 pela ferramenta WebFetch | recusada ("unable to fetch from g1.globo.com"), motivo diferente dos demais; liberar a rede pode não resolver | teste em 27/12 |
| Busca do Claude por notícias de Manaus | útil, mas irregular: achou notícia do dia e misturou itens de 45, 115 e 790 dias | teste em 27/12 |

## Fluxo proposto

1. **~5h (Manaus):** tarefa agendada começa. Folga para refazer antes das 7h30.
2. **Coleta (script):** RSS e páginas dos portais, `visto_em`, duplicatas, data (D32). Item sem data confirmada não entra como "de hoje".
3. **Complemento (busca do Claude):** só para lacunas; exige URL e data confirmadas.
4. **Seleção e roteiro (Claude, assinatura):** briefing com fatos e fontes, depois diálogo por bloco (D11, D12, D35).
5. **Checagem:** script confere números, nomes e datas; Claude relê contra o briefing.
6. **Voz (script + API Gemini):** cada bloco inteiro, com os dois locutores, em uma chamada.
7. **Montagem (script + ffmpeg).**
8. **Entrega:** mp3, roteiro e descrição no Google Drive; aviso ao Tap.
9. **Publicação:** manual no Spotify no começo; feed próprio depois.

O Google Apps Script não é necessário nesta versão.

## Custo da voz (NÃO verificado na página oficial)

Fontes de terceiros ([eesel](https://www.eesel.ai/blog/gemini-3-8-flash-tts-pricing)): nível gratuito com limites menores; pago a US$ 9 por 1M tokens de áudio até 31/12/2026, dobrando em 01/01/2027. A 25 tokens/s, 10 min = 15.000 tokens: ~US$ 0,14 por episódio, ~US$ 0,27 em 2027; 22 episódios/mês = ~US$ 6 em 2027.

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

1. Portais respondem a partir da nuvem (T1).
2. Uma chamada à API de voz com dois locutores (Teste 8).
3. Um episódio completo sob comando, medindo consumo e custo.
4. Só então agendar.
