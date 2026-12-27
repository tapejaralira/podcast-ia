# Bubuia News — instruções para o Claude

Podcast diário de notícias do Amazonas/Manaus, produzido quase todo por automação e IA. O dono do projeto é o Tap. **Idioma de trabalho: português do Brasil.**

## Fase atual

**Estudo de viabilidade e recomeço — ainda não estamos desenvolvendo.** O código em `src/` e `web-interface/` é a versão antiga, que ficou complexa e cara. Serve de referência e matéria-prima, não é para ser expandido.

## Ao iniciar qualquer sessão (obrigatório)

1. Leia `docs/estudo/STATUS.md` — onde paramos, o que foi decidido, qual é o próximo passo.
2. Leia `docs/estudo/README.md` (índice) e os arquivos do estudo relevantes à tarefa.
3. Resuma ao Tap em poucas linhas onde estamos e proponha o próximo passo. Não recomece análises já feitas.

## Ao encerrar ou quando o Tap pedir para parar

Atualize `docs/estudo/STATUS.md` (o que mudou, decisões novas, próximos passos, perguntas pendentes), registre decisões em `docs/estudo/07-decisoes.md`, faça commit e push na branch da sessão.

## Regras do projeto

- **Simplicidade é requisito.** Nenhuma funcionalidade ou módulo novo sem entrega mínima que o exija, conforme `docs/estudo/09-plano-de-entregas.md`. Um marco só começa quando o anterior funciona.
- **Nada de código novo até o estudo chegar ao suficiente para o Nível 0** (ver `docs/estudo/09-plano-de-entregas.md`) sem o Tap pedir explicitamente. Princípio: esqueleto ponta a ponta mínimo primeiro, complexidade depois.
- **Custo é critério de decisão.** Nenhuma chamada paga (TTS, LLM) em teste sem estimar o custo antes e avisar o Tap.
- **Preços e versões de ferramentas só entram nos documentos verificados em fonte oficial, com data e URL.** Nunca de memória.
- **Decisões** vão para `docs/estudo/07-decisoes.md` (ID, data, contexto, opções, escolha, motivo). Não reabrir decisão registrada sem motivo novo.
- **Dúvidas que dependem do Tap** vão para `docs/estudo/08-perguntas-abertas.md`.
- Não inventar dados do projeto antigo: medir ou perguntar.
- Segredos (chaves de API) nunca no repositório.
- Não criar pull request nem mesclar sem o Tap pedir.

## Coleta de notícias: fontes e fallback (testado na nuvem em 2026-12-27)

Detalhes e resultados em `docs/estudo/13-linha-editorial.md`, seção 8.

**Leitura direta, nesta ordem, por script (curl/Python):**
1. g1 Amazonas, só pelo RSS: `https://g1.globo.com/rss/g1/am/amazonas/` (texto completo).
2. Portal do Holanda: `https://www.portaldoholanda.com.br/amazonas` (horários em UTC; traz os desligamentos de energia).
3. A Crítica: `https://www.acritica.com/feed/` (paginar com `?paged=N`).
4. Portal do Marcos Santos: `https://www.portalmarcossantos.com.br/` (página inicial; o feed dá 403).
5. Diário da Capital: `https://diariodacapital.com/` (página inicial; o feed parou em 2025).

**Oficiais (serviço, saúde, agenda):** Prefeitura `https://www.manaus.am.gov.br/feed/`; Agência Amazonas `https://www.agenciaamazonas.am.gov.br/` (página inicial, não o feed); FVS-RCP `https://www.fvs.am.gov.br/`; Águas de Manaus `https://www.aguasdemanaus.com.br/feed/`.

**Só como pauta:** Amazonas Atual `https://amazonasatual.com.br/feed/` (título e resumo; o site recusa a página). Confirmar em outra fonte.

**Não acessar:** D24am e Google News (o `robots.txt` proíbe o Claude); RealTime1 e Em Tempo (403).

**Regras:**
- Erro 403, bloqueio anti-robô, paywall ou timeout: não insistir no domínio nem disfarçar o acesso. Buscar o mesmo fato com `WebSearch` em outro portal aberto.
- Trecho de resultado de busca serve para achar a pauta, não como fonte. O fato só entra depois de lido numa página aberta; se nenhuma abrir, fica fora e vai para a lista de lacunas.
- Uma fonte fora do ar não derruba a edição: registrar a falha e seguir.
- Conferir a data de cada matéria. Fonte oficial informa serviço; não repetir elogio a gestor.

## Mapa do repositório

- `fluxo/` — código novo: `capturar.py` (notícias) e `conferir.py` (roteiro pronto para voz). `edicoes/AAAA-MM-DD/` — resultado de cada edição.
- `docs/estudo/` — estudo vivo (fonte da verdade do planejamento). `STATUS.md` é o ponto de entrada.
- `docs/*.md` (fora de `estudo/`) — documentação antiga; considerar obsoleta até revisão.
- `src/`, `web-interface/`, `data/`, `assets/` — projeto antigo (referência).
- `ROADMAP.md` — roadmap antigo, superado por `docs/estudo/09-plano-de-entregas.md`.

## Comandos úteis

- `/retomar` — carrega o contexto e resume o estado.
- `/encerrar` — salva o estado da sessão nos documentos e faz commit/push.
