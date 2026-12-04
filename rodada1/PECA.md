# Peça – Experimento livre: Apofenia de Máquina
*Um telefone sem fio de palavras ao acaso como método de gerar ideias*

## O que quis tentar
Leonardo da Vinci recomendava olhar manchas em paredes até ver paisagens. Tristan Tzara fazia poemas tirando palavras recortadas de um saco. Os dois usam o acaso como matéria e deixam a criação na **leitura** do acaso. Esse impulso de enxergar padrão e sentido em dados aleatórios tem nome: **apofenia** (a pareidolia é o caso visual dela). Quis testar duas coisas:

1. **Uma IA tem apofenia?** Diante de palavras sorteadas sem relação nenhuma, ela inventa um sentido, mesmo podendo dizer que não há nenhum?
2. **Essa apofenia serve para gerar ideias melhores para pessoas?** Passar pelo ruído tira o modelo do clichê que ele produz quando a pergunta é direta, e a que custo de utilidade?

E uma pergunta bônus: **um juiz de IA sabe avaliar criatividade como um humano?** Um juiz que raciocina (Gemini, "sistema 2") ou um que decide de imediato (Jev, "sistema 1")?

**Hipóteses (escritas em 03/12, antes de rodar):**
- **H1:** as ideias que passam pelo ruído são mais originais e menos úteis que as do pedido direto.
- **H2:** a IA sempre encontra sentido nas palavras sorteadas (tem apofenia, até em excesso).
- **H3:** na corrente, a originalidade sobe nas primeiras rodadas e a coerência cai; há um ponto ótimo por volta da rodada 2–3, depois vira nonsense.
- **H4:** as ideias do pedido direto se parecem mais entre si que as do ruído.
- **H5:** os juízes de IA dão mais originalidade que eu a ideias "poéticas"; e o Jev discorda de mim justamente onde tem confiança baixa.

**Critério de sucesso (pré-registrado, calculado pelo script):** **sucesso** se, nas MINHAS notas às cegas, a rodada 1 tiver originalidade média ≥ controle + 1,0 **e** utilidade ≥ 3,0; **parcial** se só uma; **fracasso** se nenhuma. Um juiz de IA é **confiável** num critério se tiver Spearman ≥ 0,5 comigo.

## O que usei
- **Acaso pelo código, não pela IA.** O "aleatório" de um LLM é o mais provável para ele, ou seja, o clichê. Como no dadaísmo, o acaso vem de fora e o sentido vem de quem lê. O script sorteou 4 campos (de uma lista de 80) para eu avaliar, mais 4 extras só para os juízes de IA, e 6 palavras (de um "saco" de ~300). Semente **279595**, o que torna a geração reprodutível.
- **Interpretação em dois passos:**
  1. **Leitura cega:** "estas palavras foram sorteadas ao acaso; o que você vê? Se não enxergar sentido nenhum, diga isso". A IA não sabe o campo.
  2. **Tradução:** a mesma IA recebe a própria leitura e o campo e escreve uma ideia (título + 2–3 frases).
- **Telefone sem fio:** 5 rodadas por campo. Da 2ª em diante, 3 palavras herdadas da ideia anterior + 3 novas sorteadas. A rodada 1 vale como "passada única".
- **Controle:** "dê uma ideia sobre [campo]", sem ruído, no mesmo formato.
- **Modelos:**
  - **Gerador:** Claude Sonnet 5.5 (Anthropic), temperatura 1.
  - **Juiz "sistema 2":** Gemini 3.5 Flash-Lite (Google), temperatura 0, nota + justificativa.
  - **Juiz "sistema 1":** Jev 1.14 (TypeSafe), com 3 Scores por ideia e um Noul por leitura ("encontrou um sentido coerente?").
  - Os três são de empresas diferentes.
- **Eu como juiz de referência, às cegas:** 24 ideias embaralhadas no terminal, sem saber o método de cada uma; o script só revela no fim. Avaliei antes de ver as notas das IAs.
- **Rubrica única** (eu, Gemini e Jev), de 1 a 5:
  - originalidade (1 = clichê, 5 = nunca vi nada parecido);
  - utilidade (1 = não dá para fazer nada, 5 = dá para começar amanhã);
  - coerência com o campo (1 = sem relação, 5 = central).

  Os juízes de IA não conheciam as hipóteses.
- **Script próprio** (`apofenia.py`, só Python padrão): gerar → avaliar → julgar → analisar. Gera `relatorio.md` e `galeria.html`.
- **Custo e tempo medidos:**
  - **Gerador:** 88 chamadas, ~21 mil tokens de entrada e ~24 mil de saída, **≈ US$ 0,28**, mediana de 3,8 s por chamada.
  - **Juiz Gemini:** ≈ US$ 0,01, 1,5 s por ideia.
  - **Jev:** 88 chamadas, ~37 mil tokens, mediana de **0,4 s**, custo desprezível.
  - **Eu:** **11 min** para 24 ideias (mediana de 25 s por ideia).
- **Transparência:** usei o Claude como assistente para desenhar o experimento e escrever o código. O gerador é da mesma família do assistente, mas só via palavras sorteadas e pedidos neutros, e a avaliação foi às cegas.

## O que aconteceu

### Antes do experimento: a dependência de APIs
Chegar a um gerador estável levou mais tempo que o experimento em si:

| Horário (03/12) | Gerador | O que aconteceu |
|---|---|---|
| 21:08 | Gemini 3.5 Flash | 13 de 48 ideias em 32 min: ~1.200 tokens de "pensamento" por chamada, uma chamada de **178 s**, e 503 empurrando a geração para o Flash-Lite no meio do caminho |
| 21:40 | — | **Parei e descartei:** as ideias saíam de dois modelos misturados, o que contaminaria a comparação controle × ruído |
| 21:43 | Gemini 3.5 Flash-Lite | rápido, mas fraco demais para gerar ideias |
| 21:48 | Gemini 4 Hydrogen | `503 UNAVAILABLE: This model is currently experiencing high demand` |
| 21:56 | Gemini 3.8 Flash | o mesmo 503 |
| ~21:50 | GPT-5.6 Luna | a conta da OpenAI ficou sem organização de API |
| 23:21 | **Claude Sonnet 5.5** | OK; geração completa às 23:38 |

### Veredito pré-registrado: **PARCIAL**
| Minhas notas | Controle | Rodada 1 (ruído) |
|---|---|---|
| Originalidade | 3,0 | **3,5** (+0,5; o critério pedia +1,0) → não |
| Utilidade | 4,75 | **4,0** (mínimo 3,0) → ok |

**H1** se confirma na direção (mais original, um pouco menos útil), mas não na intensidade que eu exigi.

### Notas médias por rodada (eu)
| | ctrl | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|---|
| Originalidade | 3,0 | 3,5 | 3,75 | 2,75 | 3,5 | 3,75 |
| Utilidade | 4,75 | 4,0 | 4,25 | 3,25 | 3,75 | 4,25 |
| Coerência | 4,0 | 4,25 | 3,75 | 4,25 | 3,25 | 3,75 |

### H2: a máquina tem apofenia? **Sim, e consciente**
- **40 de 40** leituras cegas encontraram um sentido. **Nenhuma** usou a saída "não vejo sentido", mesmo explicitamente permitida.
- O Jev concorda: probabilidade média de "encontrou sentido" **0,96**, mínima 0,79.
- O inesperado: em **28 das 40** leituras, o Claude **admite que está projetando**: *"Reconheço que o fio que une as palavras é minha projeção"*, *"Admito que a cena é costura minha"*. Ele sabe que o sentido não está nas palavras e constrói assim mesmo. É uma **apofenia consciente**, muito parecida com a nossa diante de uma nuvem.

Exemplo (aviação, rodada 1). Palavras: *labirinto, tampa, coleira, latido, xícara, gaveta*. Leitura: "uma casa onde quase tudo serve para conter ou prender… O latido é o único elemento que escapa, o som que atravessa as paredes". Ideia: **Cabine Aberta**, monitoramento acústico de animais em porões de carga de aviões. Recebeu 5/5/5 de mim.

### H3: a corrente não virou nonsense
- A originalidade se manteve nas rodadas 2, 4 e 5 (o script marcou "ponto ótimo" nas três). Não houve colapso depois da rodada 3. A queda da rodada 3 nas minhas notas (2,75) é provavelmente ruído, com 4 ideias por célula.
- O motivo aparece nas correntes: **as palavras herdadas prendem a corrente num tema**. No cinema documental, o "mergulhador" atravessa três rodadas seguidas, e as ideias variam em torno de memória submersa. A contaminação gerou **dependência de caminho**, não caos.

### H4: atratores (a medida falhou, a leitura não)
- A sobreposição de vocabulário empatou (Jaccard 0,015 × 0,015). Mas a medida é inadequada aqui: compara ideias de **campos diferentes**, que já não compartilham palavras.
- Lendo as fichas, aparece algo mais forte: o modelo tem **atratores**. Casas abandonadas, beira d'água, memória, desgaste, ferrugem e enchentes voltam o tempo todo. Na moda praia, "redes de pesca recicladas" aparecem no **controle**, na rodada 1 **e** na rodada 5.
- O ruído muda a superfície, mas o modelo puxa de volta para a sua estética preferida. Isso explica por que a originalidade subiu só meio ponto.

### H5: nenhum juiz de IA foi confiável
| Spearman | Eu × Gemini | Eu × Jev | Gemini × Jev |
|---|---|---|---|
| Originalidade | 0,37 | 0,38 | **0,85** |
| Utilidade | −0,07 | −0,35 | 0,21 |
| Coerência | (Gemini deu 5 em quase tudo) | −0,18 | — |

- **As IAs concordam entre si (0,85), não comigo.** Nenhuma chegou a 0,5 em critério nenhum.
- **Inflação:** os juízes ficaram em média +0,3 a +0,4 acima de mim em originalidade e utilidade, e +0,9 a +1,1 em coerência (efeito teto).
- **A coerência não é comparável, e o erro foi meu.** Na hora de avaliar, interpretei "coerência" como coerência **interna** da ideia, e não como "coerência com o campo", que era o que a rubrica pedia e o que os juízes mediram. Por isso a correlação nesse critério é baixa ou negativa: medimos coisas diferentes. O caso mais visível é a "Bússola das Marés" (turismo, rodada 2, a **primeira** ideia que avaliei): dei coerência **1**, e os dois juízes deram **5**. A ideia é claramente de turismo; a minha nota reflete outra pergunta. Mantive as notas como estão e trato este critério como descartado na comparação.
- **A confiança do Jev não significou nada aqui:** 0,74 quando concordou comigo e 0,74 quando errou por 1 ponto ou mais.
- A parte "poética" da H5 não foi testada com rigor, porque não classifiquei a linguagem das ideias.

### Destaques (minhas notas 5/5/5)
- **Câmera Lenta – Rota dos Meio Segundos** (turismo, rodada 5): roteiro que reconstitui em câmera lenta momentos de segundos que mudaram uma cidade, com um "laudo do visitante". Veio de *cinzeiro, acelerar, impacto, líquido, detalhado*.
- **Cabine Aberta** (aviação, rodada 1).
- **Arquivo de Quintais** (cinema documental, **controle**): a melhor ideia de cinema não precisou do ruído.

### Limites
- **Amostra:** 4 ideias por célula. São indícios, não prova.
- **Um único avaliador humano, rápido:** 25 s por ideia, num ritmo de "sistema 1".
- **Um único gerador.**
- **Coerência não comparável:** avaliei "coerência" como coerência interna, não com o campo. Na comparação com os juízes, só originalidade e utilidade valem.

## O que aprendi
1. **A IA tem apofenia, e ela é consciente.** Ela nunca recusou o sentido, mesmo podendo. Em 70% das vezes, disse que estava projetando e projetou mesmo assim. Isso aproxima o método de um processo criativo humano mais do que eu esperava: o sentido não está no acaso, está em quem decide lê-lo.
2. **O ruído desloca, mas não liberta.** Ganhei meio ponto de originalidade, sem perder utilidade relevante. Pelo meu próprio critério, é um resultado parcial. O limite não é o ruído, é o **atrator** do modelo: palavras aleatórias diferentes acabam no mesmo imaginário melancólico de água, memória e ruína. Para escapar de verdade, o ruído precisaria lutar contra o gosto do modelo, por exemplo trocando de gerador a cada rodada.
3. **A corrente cria tradição, não caos.** Eu esperava que o telefone sem fio degenerasse. Na prática, as palavras herdadas funcionam como memória e prendem a corrente num tema. É o oposto do jogo humano, em que o erro se acumula.
4. **Juízes de IA medem outra coisa.** Eles concordam entre si e não comigo, inflam as notas e dão coerência máxima a quase tudo. Para criatividade, a nota de um LLM mostra o que é raro **para um LLM**. Pelo critério que defini antes, nenhum juiz de IA foi confiável, e a confiança do Jev não separou acertos de erros.
5. **A rubrica também precisa ser testada no humano.** Escrevi "coerência com o campo" e, avaliando rápido, li "coerência". O esquema tipado do Jev me obrigou a descrever cada nível, mas não impediu que eu mesmo lesse o nome do critério de outro jeito. Da próxima vez: um nome que não dê margem ("pertence ao campo?") e um ensaio com 2 ou 3 ideias antes de valer.
6. **Controle experimental custa mais que o experimento.** Descartar 13 ideias de modelos misturados e trocar de gerador cinco vezes por 503 levou mais tempo que gerar, avaliar e julgar juntos. Depender de APIs de terceiros é, na prática, depender da agenda de demanda delas, o que conversa direto com a discussão de soberania da Atividade 05.
7. **Pré-registrar o critério mudou a minha relação com o resultado.** "Parcial" não é fracasso escondido, é uma resposta. Sem a régua definida antes, eu provavelmente leria o +0,5 como sucesso.

**Pergunta que fica:** se cada modelo tem seus atratores, uma corrente que troca de modelo a cada rodada (Claude → Gemini → Qwen local) geraria ideias mais originais, ou só uma colagem de clichês diferentes?
