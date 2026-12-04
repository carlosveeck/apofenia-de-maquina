# Apofenia de Máquina
**Um telefone sem fio de palavras ao acaso como método de gerar ideias.**
Experimento da disciplina de Criatividade Computacional (CriaComp, CIn/UFPE), dezembro de 2026.

## A ideia
Leonardo da Vinci olhava manchas em paredes até ver paisagens; Tristan Tzara tirava palavras recortadas de um saco para fazer poemas. Os dois usam o acaso como matéria e deixam a criação na **leitura** do acaso. Esse impulso de ver sentido em dados aleatórios se chama **apofenia**.

Aqui, o **código** sorteia um campo de conhecimento e seis palavras sem relação. Uma IA lê as palavras **sem saber o campo** ("o que você vê? se não vir sentido, diga") e só depois transforma a leitura numa ideia para o campo. Numa corrente (o telefone sem fio), três palavras de cada ideia se misturam a três novas sorteadas, por 5 rodadas. Cada campo tem também um **controle** ("dê uma ideia sobre [campo]", sem ruído).

As ideias são avaliadas **às cegas** por um humano e por dois juízes de IA, com a mesma rubrica (originalidade, utilidade, pertence ao campo?, de 1 a 5):
- **Gemini 3.5 Flash-Lite**, juiz "sistema 2": raciocina e justifica;
- **Jev** (TypeSafe), juiz "sistema 1": decisão tipada com confiança.

## Principais resultados (2 rodadas, 8 campos, 48 ideias avaliadas por humano)
- **A IA tem apofenia, e consciente:** 80/80 leituras cegas encontraram sentido, nenhuma recusou, e 55/80 admitem que o sentido é projeção ("Reconheço que o fio que une as palavras é minha projeção").
- **O ruído aumenta a originalidade e reduz um pouco a utilidade,** nas duas rodadas. Mas o tamanho do efeito variou muito (+0,5 e +1,75): o critério de sucesso pré-registrado deu **PARCIAL** numa rodada e **SUCESSO** na outra. Com 4 campos, o veredito depende do sorteio.
- **O modelo tem dois atratores:** o pedido direto puxa para "app + sensores + IA"; o ruído puxa para uma estética de abandono, memória e água.
- **Juízes de IA:** passaram a concordar com o humano em originalidade (Spearman 0,68 e 0,59) depois de corrigirmos a rubrica, mas não em utilidade. No critério do campo, o Gemini dá 5 para tudo. A confiança do Jev não separou acertos de erros.

Relato completo, com o processo, os erros e as correções: **[PECA.md](PECA.md)**.

## Estrutura
| Caminho | O que é |
|---|---|
| `apofenia.py` | o experimento inteiro (só biblioteca padrão do Python) |
| `campos.txt`, `palavras.txt` | as listas sorteadas (edite à vontade) |
| `rodada1/`, `rodada2/` | resultados publicados: dados em JSON, `relatorio.md` e `galeria.html` (abra no navegador) |
| `PECA.md` | relato completo (hipóteses, processo, resultados, aprendizados) |
| `GUIA.md` | passo a passo resumido |
| `.env.example` | modelo do arquivo de chaves |

## Como replicar
Requisitos: Python 3.9+ e chaves de API (custo por rodada: ~US$ 0,30).

```bash
git clone <este repositório>
cd ApofeniaDeMaquina
cp .env.example .env        # no Windows: copy .env.example .env
# preencha ANTHROPIC_API_KEY, GEMINI_API_KEY e TYPESAFE_API_KEY no .env

python apofenia.py checar                # testa as três chaves
python apofenia.py gerar --extra 4       # ~5 min; NÃO abra dados/ antes de avaliar
python apofenia.py avaliar               # você, às cegas (~15 min, com 2 ideias de treino)
python apofenia.py julgar                # juízes de IA (notas escondidas)
python apofenia.py analisar              # revela tudo: relatorio.md + galeria.html
```

- **Reproduzir o mesmo sorteio:** `--semente 279595` (rodada 1) ou `--semente 502692` (rodada 2). Os campos e as palavras serão os mesmos; as ideias variam, porque o modelo é estocástico.
- **Trocar de gerador:** `GERADOR=gemini-4-hydrogen` ou `GERADOR=gpt-5.6-luna` (este exige `OPENAI_API_KEY` ou `OPENROUTER_API_KEY`). Para manter a comparação válida, use **um só gerador** por rodada.
- **Trocar de juiz:** `JUIZ_GEMINI=<modelo>`.
- **Mais campos:** `--campos 8`. Com 4 campos por rodada, os resultados são indícios; mais campos ajudam.

## Limites
Poucas ideias por célula, um único avaliador humano, um único gerador. Veja a seção "Limites" do [PECA.md](PECA.md).

## Licença
MIT. Feito com a ajuda do Claude (Anthropic) como assistente de desenho e código.
