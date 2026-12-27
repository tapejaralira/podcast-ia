# 13 — Linha editorial (v0.6, em teste)

Regras usadas para escrever o boletim. Mudam a cada teste; o que mudou vai para o histórico, no fim. Quando houver conflito com o arquivo 01, vale este.

**Situação:** o Tap achou o primeiro teste (`experimentos/boletim/2026-12-28.md`) satisfatório. Nada aqui é definitivo.

## 1. O que entra, em ordem de prioridade (Tap)

1. Utilidade pública, saúde, cortes e falhas de serviços (energia, água, segurança urbana).
2. Bolso, emprego, comércio, trânsito, obras, infraestrutura do interior.
3. Política com impacto direto e gasto público polêmico.
4. Meio ambiente no dia a dia (ar, fumaça, queimadas, rios).
5. Operações policiais de impacto público, sem violência.
6. Histórias humanas e conquistas locais.
7. Cultura pop, esporte local e agenda.
8. Estágios e cursos: só menção curta.

## 2. O que não entra

- Violência, homicídio, acidente com morte, crime sexual, detalhe gráfico.
- Comunicado burocrático ou propaganda de empresa.
- Notícia que só faz sentido com foto ou vídeo.
- Evento já encerrado ou prazo vencido.
- Fato que não foi confirmado na página da fonte.

## 3. Rigor

- Ler a matéria inteira, nunca escrever só pelo título.
- Todo nome, número e data precisa estar na fonte. Citar o veículo.
- Previsão é previsão: "a empresa esperava terminar ontem", e não "o conserto terminou".
- Em denúncia ou gasto público, dizer se o citado respondeu.
- Comentário só com base no que a matéria traz.
- Menor de idade: sem nome.

## 4. Abertura

- Efeméride do dia, com prioridade para o Brasil; de fora, só se for de relevância mundial.
- Só entra com fonte conferida. Sem fato confirmado, abre direto na notícia.

## 5. Texto falado

- Texto contínuo, sem títulos nem cardápio, com transição entre os assuntos.
- Números por extenso. Poucos números por notícia: os que ajudam o ouvinte.
- Lista longa (ruas, vagas) vira resumo, com indicação de onde está a completa.
- Sempre que couber, dizer o que o ouvinte pode fazer.
- Pesado no começo ou no meio; fecha leve (D18).
- Tamanho: cerca de 10 minutos, com folga (D27). O primeiro teste deu cerca de 6.

## 6. Janela de notícias

- Cada edição cobre **da última captura bem-sucedida até agora** (D32), por fonte.
- **Assunto pode voltar; matéria repetida, não (D44).** O que é barrado é o mesmo link ou a mesma informação já contada, inclusive em outro portal.
- **Assunto em andamento** (queimada, seca, greve, falta de água) volta em quantas edições precisar, desde que haja:
  - fato novo: número, decisão, desdobramento, novo local; ou
  - situação que ainda afeta o ouvinte hoje, em menção curta.
- Ao voltar, começar pela novidade e lembrar o contexto em uma frase, sem recontar tudo.
- O sistema guarda, por assunto, o que já foi dito e em que edição. Na dúvida se há novidade, a matéria segue para a lista marcada como "continuação", e quem escolhe é o Claude.
- Sem edição num dia, a seguinte cobre o buraco sozinha.

## 7. Periodicidade e horário (proposta, D37)

**Edições de segunda a sábado. Captura às 23h da véspera, episódio pronto por volta da meia-noite, publicação às 5h (Manaus).** As capturas rodam de domingo a sexta. A de domingo à noite cobre desde sexta às 23h.

- **Por que 23h:** entre 23h e 5h saem em média 1,3 matéria por noite, somando os três portais (4,9 a partir das 21h; 2,4 a partir das 22h; 0,6 a partir da meia-noite).
- **Por que 5h:** fica disponível antes dos deslocamentos. O Spotify registrou picos no Brasil às 8h e às 17h em dias úteis ([Canaltech](https://canaltech.com.br/entretenimento/audiencia-de-podcasts-e-35x-maior-nos-dias-uteis-revela-spotify-269493/)); uma análise da Megaphone apontou 5h como bom horário nos EUA ([RAIN](https://rainnews.com/luke-riley-what-time-should-you-publish-your-podcast/)). Indícios, não dados do Bubuia.
- **Texto:** "hoje" é o dia da publicação, não o da captura.
- **Áudio gerado, episódio fechado (D40):** nenhuma notícia ou correção entra depois. Toda checagem acontece no texto, antes da voz.
- **Fase de revisão:** o Tap lê o **texto final**, antes de gerar a voz, só para ver o que soa esquisito ao ser lido (D42). Fatos e fontes são conferidos automaticamente.
- **Depois do áudio:** só checagem técnica (duração, cortes, volume). Com defeito, gera de novo o mesmo texto; se não resolver, não publica.
- **Erro descoberto depois:** correção na edição seguinte.
- **Limite:** um fato grave de madrugada só entra na edição seguinte.

### Medição (27/12/2026)

Horário de Manaus, sem previsão do tempo. g1: 23/11 a 20/12 (533 matérias, pela última atualização, que na amostra conferida quase sempre coincide com a publicação). Portal do Holanda, seção Amazonas: 26/11 a 20/12 (419). A Crítica, site inteiro: 11 a 20/12 (390).

| Fonte | Já publicado às 18h | às 21h | Entre 21h e 5h, por dia | Pico |
|---|---|---|---|---|
| g1 Amazonas | 80% | 95% | 1,2 | 8h–11h e 13h–14h |
| Portal do Holanda | 76% | 90% | 1,8 | 6h (15%) |
| A Crítica | 82% | 96% | 1,9 | 8h e 16h |

Média de matérias por dia:

| Fonte | Seg a sex | Sábado | Domingo |
|---|---|---|---|
| g1 Amazonas | 21,5 | 14,2 | 11,2 |
| Portal do Holanda | 18 | 12,8 | 13,2 |
| A Crítica | 48 | 29 | 22 |

A Crítica teve só dois fins de semana na amostra; tratar como indício.

**Leitura:** às 23h o dia está praticamente todo publicado. O domingo rende perto de metade de um dia útil.

## 8. Fontes: resultado do teste (nuvem, 27/12/2026)

A lista em vigor fica no `CLAUDE.md`. Teste por script; a ferramenta `WebFetch` só foi testada com sucesso no Portal do Holanda e em A Crítica, porque ainda não enxergava os sites recém-liberados.

| Fonte | Página inicial | Feed | Matéria inteira | Uso |
|---|---|---|---|---|
| g1 Amazonas | não testada | sim, 100 itens | sim, no feed | principal |
| Portal do Holanda | sim | não tem | sim | principal |
| A Crítica | sim | sim, com páginas | sim | principal |
| Portal do Marcos Santos | sim, do dia | 403 | sim | principal |
| Diário da Capital | sim | parado em 2025 | sim | principal |
| Prefeitura de Manaus | sim | sim | sim | oficial |
| Agência Amazonas | sim | abandonado | sim | oficial |
| FVS-RCP | sim | não tem | não testada | oficial |
| Águas de Manaus | sim | sim | sim, no feed | oficial |
| Amazonas Atual | 403 | sim, só resumo | não | pauta |
| RealTime1 | 403 | 403 | não | fora |
| Em Tempo | 403 | 403 | não | fora |
| Google News | - | responde | - | fora: robots.txt proíbe o Claude |
| D24am | 403 | 403 | não | fora: robots.txt proíbe o Claude |

Sem fonte oficial direta para os desligamentos de energia; por ora vêm do Portal do Holanda.

## 9. Checagem automática (D42)

Roda sempre, antes da voz, sem depender do Tap.

**Fatos e fontes**
1. Cada notícia guarda link, data e os trechos da fonte que sustentam o texto.
2. Script: nomes, números e datas do texto precisam existir nesses trechos; matéria fora da janela ou com o mesmo link já usado é barrada.
3. Segunda leitura pelo Claude, sem ver como o texto foi escrito: compara cada afirmação com a fonte (exagero, previsão dita como fato, acusação sem resposta do citado).
4. Reprovou: reescreve o trecho, no máximo 2 vezes. Reprovou de novo: **a notícia sai** e o motivo fica registrado.
5. Se sobrarem menos notícias que o mínimo (a definir), não gera episódio e avisa.

**Leitura em voz alta**
Procurar algarismos, siglas sem regra, links, símbolos, abreviações, parênteses, frase longa demais e palavra fora do dicionário de pronúncia.

**O que o Tap corrigir vira regra** aqui ou no dicionário, para não se repetir.

**Fim da revisão (sugestão):** 6 edições seguidas, uma semana inteira, sem correção. Se voltar a aparecer erro, a revisão volta.

### Dicionário de pronúncia

| Escrita | Como ler |
|---|---|
| g1 | g um |

## Histórico

- **v0.6 (27/12/2026):** assunto em andamento pode aparecer em várias edições seguidas; só a informação repetida é barrada.
- **v0.5 (27/12/2026):** checagem de fatos e fontes 100% automática; Tap revisa só a leitura do texto, nos primeiros episódios.

- **v0.4 (27/12/2026):** áudio gerado fecha o episódio; revisão passa a ser no texto.
- **v0.3 (27/12/2026):** captura passa de 5h para 23h e publicação de 7h30 para 5h (proposta).
- **v0.2 (27/12/2026):** lista fixa de fontes e regra de fallback, a pedido do Tap, com o resultado dos testes.

- **v0.1 (27/12/2026):** primeira versão, com as regras enviadas pelo Tap e o que se aprendeu no primeiro teste.
