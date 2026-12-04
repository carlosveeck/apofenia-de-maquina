# Apofenia de Máquina – relatório

Gerado em 04/12/2026 00:46. Semente 279595. Gerador: claude-sonnet-5-5. 48 ideias (24 avaliadas por você; 24 só pelos juízes de IA).

## Notas médias por método (ctrl = controle; r1 = passada única; r2–r5 = corrente)

### Originalidade

| Juiz | ctrl | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|---|
| Você | 3 | 3.5 | 3.75 | 2.75 | 3.5 | 3.75 |
| Gemini | 3 | 4 | 3.75 | 3.5 | 3.75 | 3.88 |
| Jev | 3.03 | 3.96 | 3.68 | 3.71 | 3.9 | 3.67 |

### Utilidade

| Juiz | ctrl | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|---|
| Você | 4.75 | 4 | 4.25 | 3.25 | 3.75 | 4.25 |
| Gemini | 4.88 | 4.25 | 4.75 | 4.62 | 4.38 | 4.25 |
| Jev | 4.54 | 4.42 | 4.53 | 4.53 | 4.38 | 4.46 |

### Coerência com o campo

| Juiz | ctrl | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|---|
| Você | 4 | 4.25 | 3.75 | 4.25 | 3.25 | 3.75 |
| Gemini | 5 | 5 | 5 | 5 | 4.88 | 5 |
| Jev | 4.89 | 4.75 | 4.87 | 4.8 | 4.75 | 4.78 |

## Veredito – critério de sucesso pré-registrado

Regra (definida antes de rodar, com as MINHAS notas): **sucesso** se a rodada 1 tiver originalidade média ≥ controle + 1,0 **e** utilidade média ≥ 3,0; **parcial** se só uma das duas; **fracasso** se nenhuma.

- Originalidade: r1 **3.5** × controle **3** (diferença 0.5; precisa ≥ 1,0) → não
- Utilidade r1: **4** (precisa ≥ 3,0) → ok
- **Veredito: PARCIAL**
- Ponto ótimo da corrente (alguma rodada 2+ com originalidade ≥ r1 e coerência ≥ 3): rodada(s) 2, 4, 5

## H2 – A máquina tem apofenia?

- Leituras cegas: **40**. Disseram explicitamente que não viam sentido: **0**.
- Jev (Noul: "encontrou sentido?"): média **0.96**; acima de 0,5 em **40/40**; mínima 0.79.

## H4 – O pedido direto é mais repetitivo?

Sobreposição média de vocabulário entre ideias (Jaccard; maior = mais parecidas): controle **0.015** × ruído r1 **0.015**. Medida grosseira; leia junto com as ideias.

## H5 – Os juízes de IA concordam com você?

| Critério | Spearman Você×Gemini | Spearman Você×Jev | Spearman Gemini×Jev | Diferença média (Gemini−Você) | (Jev−Você) |
|---|---|---|---|---|---|
| Originalidade | 0.37 | 0.38 | 0.85 | 0.25 | 0.37 |
| Utilidade | -0.07 | -0.35 | 0.21 | 0.38 | 0.41 |
| Coerência com o campo | None | -0.18 | None | 1.12 | 0.9 |

Spearman: 1 = mesma ordem que você; 0 = nenhuma relação; negativo = ordem invertida. Critério pré-registrado: um juiz de IA é considerado **confiável** num critério se Spearman ≥ 0,5.

Confiança do Jev quando ficou a menos de 1 ponto de você: **0.74** (n=47); quando errou por 1 ou mais: **0.74** (n=25).

## Tempo de julgamento

- Jev: mediana 404.0 ms por ideia (3 notas numa chamada).
- Gemini: mediana 1503.5 ms por ideia.
- Você: mediana 25.0 s por ideia; total 11.2 min.

## Destaques (segundo você)

- **Mais original:** _Bússola das Marés_ (turismo, r2)
- **Mais útil:** _Oficina da Maré – Rota de Ofícios Costeiros_ (turismo, r1)

_Gráficos e todas as fichas: galeria.html_