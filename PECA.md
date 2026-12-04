# Peça – Experimento livre: Apofenia de Máquina
*Um telefone sem fio de palavras ao acaso como método de gerar ideias, em duas rodadas*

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

O critério e as hipóteses valeram igualmente para as duas rodadas.

## O que usei
- **Acaso pelo código, não pela IA.** O "aleatório" de um LLM é o mais provável para ele, ou seja, o clichê. Como no dadaísmo, o acaso vem de fora e o sentido vem de quem lê.
  - Cada rodada sorteia 4 campos (de uma lista de 80) para eu avaliar, mais 4 extras só para os juízes de IA, e 6 palavras de um "saco" de ~300.
  - Sementes: **279595** (rodada 1) e **502692** (rodada 2), o que torna tudo reprodutível.
- **Interpretação em dois passos:**
  1. **Leitura cega:** "estas palavras foram sorteadas ao acaso; o que você vê? Se não enxergar sentido nenhum, diga isso". A IA não sabe o campo.
  2. **Tradução:** a mesma IA recebe a própria leitura e o campo e escreve uma ideia (título + 2–3 frases).
- **Telefone sem fio:** 5 rodadas por campo. Da 2ª em diante, 3 palavras herdadas da ideia anterior + 3 novas sorteadas. A rodada 1 da corrente vale como "passada única".
- **Controle:** "dê uma ideia sobre [campo]", sem ruído, no mesmo formato.
- **Modelos, de três empresas diferentes:**
  - **Gerador:** Claude Sonnet 5.5 (Anthropic), temperatura 1.
  - **Juiz "sistema 2":** Gemini 3.5 Flash-Lite (Google), temperatura 0, nota + justificativa.
  - **Juiz "sistema 1":** Jev 1.14 (TypeSafe), com 3 Scores por ideia e um Noul por leitura ("encontrou um sentido coerente?").
- **Eu como juiz de referência, às cegas:** 24 ideias por rodada, embaralhadas no terminal, sem o método de cada uma; o script só revela no fim. Avaliei antes de ver as notas das IAs.
- **Rubrica única** (eu, Gemini e Jev), de 1 a 5: originalidade, utilidade e um terceiro critério sobre o campo (que mudou de nome entre as rodadas, ver abaixo). Os juízes de IA não conheciam as hipóteses.
- **Script próprio** (`apofenia.py`, só Python padrão): gerar → avaliar → julgar → analisar. Gera `relatorio.md` e `galeria.html`. A rodada 1 está guardada em `rodada1/`.
- **Custo e tempo medidos, por rodada:**
  - **Gerador:** 88 chamadas, **≈ US$ 0,28–0,31**, mediana de ~3,8 s por chamada.
  - **Juiz Gemini:** ≈ US$ 0,01.
  - **Jev:** 88 chamadas, mediana de **0,4 s**, custo desprezível.
  - **Eu:** 11 min na rodada 1 (25 s por ideia) e 15 min na rodada 2 (31 s por ideia).
- **Transparência:** usei o Claude como assistente para desenhar o experimento e escrever o código. O gerador é da mesma família do assistente, mas só via palavras sorteadas e pedidos neutros, e a avaliação foi às cegas.

## O que aconteceu
O experimento teve três fases: achar um gerador que respondesse, uma primeira rodada que expôs um erro meu, e uma segunda rodada corrigida que funcionou como replicação.

### Fase 0: a dependência de APIs (03/12, 21:08 → 23:21)
| Horário | Gerador | O que aconteceu |
|---|---|---|
| 21:08 | Gemini 3.5 Flash | 13 de 48 ideias em 32 min: ~1.200 tokens de "pensamento" por chamada, uma chamada de **178 s**, e 503 empurrando a geração para o Flash-Lite no meio do caminho |
| 21:40 | — | **Parei e descartei:** as ideias saíam de dois modelos misturados, o que contaminaria a comparação controle × ruído |
| 21:43 | Gemini 3.5 Flash-Lite | rápido, mas fraco demais para gerar ideias |
| 21:48 | Gemini 4 Hydrogen | `503 UNAVAILABLE: This model is currently experiencing high demand` |
| 21:56 | Gemini 3.8 Flash | o mesmo 503 |
| ~21:50 | GPT-5.6 Luna | a conta da OpenAI ficou sem organização de API |
| 23:21 | **Claude Sonnet 5.5** | OK |

### Rodada 1 (03/12, 23:38 → 04/12, 00:46): **PARCIAL**
Campos: turismo, aviação, moda praia, cinema documental.

| Minhas notas | Controle | Rodada 1 (ruído) |
|---|---|---|
| Originalidade | 3,0 | 3,5 (+0,5; precisava +1,0) → não |
| Utilidade | 4,75 | 4,0 (mínimo 3,0) → ok |

- **Juízes de IA:** concordaram entre si em originalidade (Spearman 0,85), mas não comigo (0,37 e 0,38). Em utilidade, a correlação comigo foi até negativa. Nenhum passou no critério de 0,5.
- **O erro que eu cometi:** o terceiro critério se chamava "coerência com o campo", e eu, avaliando rápido, li como "a ideia é coerente em si?". Os juízes mediram outra coisa. O caso mais visível foi a **primeira** ideia que avaliei, a "Bússola das Marés" (turismo): dei 1, os dois juízes deram 5, e a ideia é claramente de turismo.
- **A curva da corrente** não degenerou: a originalidade se manteve nas rodadas 2, 4 e 5.

Com 4 campos, um avaliador rápido e um critério mal lido, decidi **refazer** em vez de só remendar a interpretação.

### O que corrigi entre as rodadas
1. **O critério renomeado:** "coerência com o campo" virou **"Pertence ao campo?"**, com níveis sem margem ("1 – poderia ser de qualquer outra área"). Um aviso antes da avaliação diz que a nota não é sobre a ideia ser coerente em si.
2. **Aquecimento:** 2 ideias de treino, tiradas das correntes extras, antes das 24 que valem. Elas não entram no resultado.
3. **Ideias novas, não reavaliação.** Eu já tinha visto a galeria da rodada 1, então reavaliar as mesmas ideias não seria às cegas. A rodada 2 usou outra semente e outros campos, com o mesmo gerador, as mesmas hipóteses e o mesmo critério.

### Rodada 2 (04/12, 01:01 → 01:31): **SUCESSO**
Campos: etnomusicologia, jornalismo, veterinária, medicina de emergência.

| Minhas notas | Controle | Rodada 1 (ruído) |
|---|---|---|
| Originalidade | **2,0** | **3,75** (+1,75) → ok |
| Utilidade | 4,5 | 3,25 (mínimo 3,0) → ok |

| Minhas notas por rodada | ctrl | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|---|
| Originalidade | 2,0 | 3,75 | **4,0** | 2,5 | 3,0 | 3,0 |
| Utilidade | 4,5 | 3,25 | 3,5 | 4,0 | 3,25 | 3,75 |
| Pertence ao campo? | 5,0 | 4,5 | 5,0 | 4,75 | 4,75 | 3,75 |

- **Os controles foram clichês de "solução tecnológica":**
  - jornalismo: "Radar de Promessas Locais", uma plataforma de checagem (nota 1);
  - veterinária: "Coleira Sentinela", sensores e aprendizado de máquina para cães idosos (nota 1);
  - medicina de emergência: "Triagem com IA na ambulância" (nota 2).
- **O ruído tirou do óbvio.** Em jornalismo, as palavras *caminhão, xícara, panela, ímã, cratera, terremoto* viraram a leitura "a xícara e a panela são crateras domésticas… uma cozinha tremendo". A ideia: **Mapa Doméstico dos Tremores**, reportagens multimídia sobre as vibrações do cotidiano medidas por sensores baratos em cozinhas de moradores. Recebeu 5/5/5 de mim.
- **A corrente agora se parece com a H3:** pico de originalidade na rodada 2 (4,0), queda depois, e "pertence ao campo" caindo na rodada 5 (3,75). Na rodada 1 isso não tinha aparecido.
- **Os juízes de IA:**

| Spearman com as minhas notas | Rodada 1 | Rodada 2 |
|---|---|---|
| Originalidade, Gemini | 0,37 | **0,68** ✓ |
| Originalidade, Jev | 0,38 | **0,59** ✓ |
| Utilidade, Gemini | −0,07 | 0,36 |
| Utilidade, Jev | −0,35 | 0,10 |

  Pela primeira vez, os dois juízes passaram no critério de confiabilidade em originalidade. Em utilidade, continuam abaixo e inflando as notas (+0,8 acima das minhas). No critério do campo, o Gemini deu **5 para todas as ideias** de novo (efeito teto).

### Comparando as duas rodadas: o que replicou e o que não
**Replicou (o que dá para afirmar com mais segurança):**
- **Apofenia:** 80 de 80 leituras cegas encontraram sentido, e **nenhuma** usou a saída "não vejo sentido". O Jev deu média de 0,96 nas duas rodadas.
- **Apofenia consciente:** em **55 das 80** leituras (28 e 27), o Claude **admite que está projetando**: *"Reconheço que o fio que une as palavras é minha projeção"*. Ele sabe que o sentido não está nas palavras e constrói assim mesmo.
- **Direção da H1:** nas duas rodadas, o ruído deu ideias mais originais e menos úteis que o controle.
- **Juízes inflados e com efeito teto,** e **a confiança do Jev sem significado:** 0,74/0,74 na rodada 1 e 0,71/0,71 na rodada 2, iguais nos acertos e nos erros.

**Não replicou:**
- **O tamanho do ganho:** +0,5 numa rodada, +1,75 na outra. **Só a troca dos 4 campos sorteados virou o veredito de PARCIAL para SUCESSO.**
- **O formato da curva da corrente:** estável na rodada 1, com pico e queda na rodada 2.

**Análise exploratória (não pré-registrada):** juntando as duas rodadas (8 campos), a originalidade vai de 2,5 no controle para 3,62 no ruído (+1,12), e a utilidade do ruído fica em 3,62. Passaria no critério, mas a regra foi definida por rodada, então isso fica como indício, não como veredito.

### Atratores: o modelo tem dois clichês
- **No pedido direto:** "aplicativo + sensores + IA" (coleira inteligente, triagem com IA, plataforma de dados).
- **No ruído:** uma estética melancólica de abandono e memória. Capelas abandonadas, casas antigas, beira d'água, ferrugem e enchentes voltam o tempo todo. Na rodada 1, "redes de pesca recicladas" apareceram no controle **e** no ruído da moda praia.

O ruído troca o clichê tecnológico por um clichê poético. É mais original, mas ainda é um clichê.

### Balanço das hipóteses
| Hipótese | Veredito | Evidência |
|---|---|---|
| **H1:** ruído = mais original, menos útil | **Confirmada na direção, nas duas rodadas** | Originalidade: controle 3,0 → 3,5 (R1) e 2,0 → 3,75 (R2). Utilidade: 4,75 → 4,0 (R1) e 4,5 → 3,25 (R2). A intensidade variou muito entre as rodadas. |
| **H2:** a IA sempre encontra sentido | **Confirmada e replicada** | 80/80 leituras com sentido, 0 recusas, mesmo com a saída permitida. Jev: 0,96 de média. Além do previsto: 55/80 admitem que é projeção (apofenia consciente). |
| **H3:** a corrente melhora e depois vira nonsense | **Parcial** | R1: sem queda nenhuma. R2: pico na rodada 2 (4,0), queda depois e "pertence ao campo" caindo na rodada 5 (3,75). Em nenhuma rodada virou nonsense: as palavras herdadas prendem a corrente num tema (dependência de caminho). |
| **H4:** o pedido direto é mais repetitivo | **Parcial, só qualitativa** | A medida de vocabulário não serviu (compara campos diferentes: 0,015 × 0,015 na R1; 0,015 × 0,007 na R2). Lendo as ideias, o controle repete "app + sensores + IA", mas o ruído também repete o seu clichê (abandono, memória, água). Os dois têm atratores; são atratores diferentes. |
| **H5a:** os juízes dão mais originalidade a ideias "poéticas" | **Não testada** | Não classifiquei a linguagem das ideias. Indício lateral: os juízes inflaram mais a utilidade (+0,8 na R2) que a originalidade (+0,3 a +0,4). |
| **H5b:** o Jev erra onde tem confiança baixa | **Refutada nas duas rodadas** | Confiança média igual nos acertos e nos erros: 0,74/0,74 (R1) e 0,71/0,71 (R2). |
| **Critério de sucesso pré-registrado** | **PARCIAL (R1), SUCESSO (R2)** | Juntando as duas (exploratório, não pré-registrado): +1,12 de originalidade e utilidade 3,62, o que passaria. |

### Limites
- **Amostra:** 4 campos por rodada; 8 no total.
- **Um único avaliador humano**, e três mudanças ao mesmo tempo entre as rodadas (rubrica, aquecimento, mais calma: 31 s contra 25 s por ideia). Não dá para saber qual delas melhorou a concordância com os juízes.
- **Um único gerador.**
- **Critério do campo na rodada 1 não comparável,** pelo erro de leitura.
- **A medida de repetição (Jaccard)** compara ideias de campos diferentes e é inadequada. A H4 se sustenta só pela leitura qualitativa dos atratores.

## O que aprendi
1. **A IA tem apofenia, e ela é consciente, e isso replicou.** Em 80 leituras ela nunca recusou o sentido, mesmo podendo. Em cerca de 70% das vezes, disse que estava projetando e projetou mesmo assim. É o achado mais sólido do experimento, e o que mais aproxima o método de um processo criativo humano: o sentido não está no acaso, está em quem decide lê-lo.
2. **Com 4 campos, o veredito é sorte de sorteio.** A mesma regra, o mesmo modelo e o mesmo avaliador deram PARCIAL e SUCESSO. Sem a segunda rodada, eu teria uma conclusão firme e errada, qualquer que fosse. Replicar foi o passo mais importante do experimento.
3. **O ruído troca de clichê.** O pedido direto puxa para "app + IA"; o ruído puxa para melancolia e ruína. O ganho de originalidade é real nas duas rodadas, mas o modelo continua com um gosto próprio. Para escapar de verdade, talvez seja preciso trocar de modelo no meio da corrente.
4. **A rubrica também precisa ser testada no humano.** Escrevi "coerência com o campo" e li "coerência". O esquema tipado do Jev me obrigou a descrever cada nível, mas não impediu que eu lesse o nome do critério de outro jeito. Renomear, avisar e aquecer resolveu: na rodada 2, os juízes de IA passaram a concordar comigo em originalidade.
5. **Juízes de IA servem para originalidade, não para utilidade nem para pertencimento.** Depois das correções, Gemini e Jev passaram de 0,5 em originalidade. Em utilidade, inflam e discordam; no critério do campo, o Gemini dá 5 para tudo. E a confiança do Jev não separou acertos de erros em nenhuma das rodadas.
6. **Controle experimental custa mais que o experimento.** Descartar 13 ideias de modelos misturados e trocar de gerador cinco vezes por 503 levou mais tempo que as duas rodadas juntas. Depender de APIs de terceiros é depender da agenda de demanda delas, o que conversa direto com a discussão de soberania da Atividade 05.
7. **Pré-registrar o critério mudou a minha relação com o resultado.** Na rodada 1, "parcial" foi uma resposta, não um fracasso escondido. Na rodada 2, o "sucesso" veio com a lição de que, sem replicação, ele valeria tão pouco quanto o "parcial".

**Pergunta que fica:** se cada modelo tem seus atratores, uma corrente que troca de modelo a cada rodada (Claude → Gemini → Qwen local) geraria ideias mais originais, ou só uma colagem de clichês diferentes?
