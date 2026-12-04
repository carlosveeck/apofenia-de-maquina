# Apofenia de Máquina – relatório

Gerado em 04/12/2026 01:31. Semente 502692. Gerador: claude-sonnet-5-5. 48 ideias (24 avaliadas por você; 24 só pelos juízes de IA).

## Notas médias por método (ctrl = controle; r1 = passada única; r2–r5 = corrente)

### Originalidade

| Juiz | ctrl | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|---|
| Você | 2 | 3.75 | 4 | 2.5 | 3 | 3 |
| Gemini | 2.62 | 4 | 3.88 | 3.5 | 3.38 | 3.75 |
| Jev | 2.76 | 3.78 | 3.8 | 3.56 | 3.6 | 3.6 |

### Utilidade

| Juiz | ctrl | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|---|
| Você | 4.5 | 3.25 | 3.5 | 4 | 3.25 | 3.75 |
| Gemini | 5 | 4.38 | 4.25 | 4.25 | 4.25 | 4.5 |
| Jev | 4.54 | 4.41 | 4.46 | 4.38 | 4.41 | 4.4 |

### Pertence ao campo?

| Juiz | ctrl | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|---|
| Você | 5 | 4.5 | 5 | 4.75 | 4.75 | 3.75 |
| Gemini | 5 | 5 | 5 | 5 | 5 | 5 |
| Jev | 4.89 | 4.81 | 4.67 | 4.77 | 4.7 | 4.6 |

## Veredito – critério de sucesso pré-registrado

Regra (definida antes de rodar, com as MINHAS notas): **sucesso** se a rodada 1 tiver originalidade média ≥ controle + 1,0 **e** utilidade média ≥ 3,0; **parcial** se só uma das duas; **fracasso** se nenhuma.

- Originalidade: r1 **3.75** × controle **2** (diferença 1.75; precisa ≥ 1,0) → ok
- Utilidade r1: **3.25** (precisa ≥ 3,0) → ok
- **Veredito: SUCESSO**
- Ponto ótimo da corrente (alguma rodada 2+ com originalidade ≥ r1 e coerência ≥ 3): rodada(s) 2

## H2 – A máquina tem apofenia?

- Leituras cegas: **40**. Disseram explicitamente que não viam sentido: **0**.
- Jev (Noul: "encontrou sentido?"): média **0.96**; acima de 0,5 em **40/40**; mínima 0.78.

## H4 – O pedido direto é mais repetitivo?

Sobreposição média de vocabulário entre ideias (Jaccard; maior = mais parecidas): controle **0.015** × ruído r1 **0.007**. Medida grosseira; leia junto com as ideias.

## H5 – Os juízes de IA concordam com você?

| Critério | Spearman Você×Gemini | Spearman Você×Jev | Spearman Gemini×Jev | Diferença média (Gemini−Você) | (Jev−Você) |
|---|---|---|---|---|---|
| Originalidade | 0.68 | 0.59 | 0.81 | 0.38 | 0.32 |
| Utilidade | 0.36 | 0.1 | 0.36 | 0.79 | 0.74 |
| Pertence ao campo? | None | -0.17 | None | 0.38 | 0.07 |

Spearman: 1 = mesma ordem que você; 0 = nenhuma relação; negativo = ordem invertida. Critério pré-registrado: um juiz de IA é considerado **confiável** num critério se Spearman ≥ 0,5.

Confiança do Jev quando ficou a menos de 1 ponto de você: **0.71** (n=50); quando errou por 1 ou mais: **0.71** (n=22).

## Tempo de julgamento

- Jev: mediana 405.5 ms por ideia (3 notas numa chamada).
- Gemini: mediana 1449.0 ms por ideia.
- Você: mediana 31.0 s por ideia; total 15.2 min.

## Destaques (segundo você)

- **Mais original:** _Coros em Ruínas: Acústica e Memória Vocal de Capelas Abandonadas_ (etnomusicologia, r2)
- **Mais útil:** _Radar de Promessas Locais_ (jornalismo, controle)

_Gráficos e todas as fichas: galeria.html_