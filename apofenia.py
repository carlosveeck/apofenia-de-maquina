#!/usr/bin/env python3
"""
Apofenia de Máquina – um telefone sem fio de palavras ao acaso.

Etapas (rode em ordem, dentro desta pasta):
  python apofenia.py checar     testa as chaves do gerador e do Jev (rode antes de tudo)

Gerador padrão: claude-sonnet-5-5 (troque com $env:GERADOR="gpt-5.6-luna", que exige OPENAI_API_KEY ou OPENROUTER_API_KEY).
Juiz: gemini-3.5-flash-lite (troque com $env:JUIZ_GEMINI).
  python apofenia.py gerar      sorteia campos e palavras, gera leituras cegas e ideias (não mostra nada)
  python apofenia.py avaliar    VOCÊ dá notas às cegas (ideias embaralhadas; pode parar e continuar)
  python apofenia.py julgar     juízes de IA: Gemini ("sistema 2") e Jev ("sistema 1")
  python apofenia.py analisar   revela os métodos, calcula tudo, gera relatorio.md e galeria.html

Opções do gerar: --campos 4 --rodadas 5 --extra 0 --semente 1234
  --extra N gera N correntes a mais, avaliadas só pelos juízes de IA.
Chaves: GEMINI_API_KEY e TYPESAFE_API_KEY, lidas do .env desta pasta ou de ..\\JevVsLLM\\.env
Só biblioteca padrão do Python.
"""
import json, math, os, random, re, statistics, sys, time, urllib.error, urllib.request, html

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(AQUI, "dados")
ARQ_GERACAO = os.path.join(DADOS, "geracao.json")
ARQ_HUMANO = os.path.join(DADOS, "notas_humano.json")
ARQ_JUIZES = os.path.join(DADOS, "notas_juizes.json")

GEMINI_URL = os.environ.get("GEMINI_URL", "https://generativelanguage.googleapis.com/v1beta")
JEV_URL = os.environ.get("JEV_URL", "https://api.typesafe.ai/v1/systemone")
GERADOR = [m.strip() for m in os.environ.get("GERADOR", "claude-sonnet-5-5").split(",")]
JUIZ_GEMINI = [m.strip() for m in os.environ.get("JUIZ_GEMINI", "gemini-3.5-flash-lite").split(",")]
JEV_MODEL = os.environ.get("JEV_MODEL", "jev-latest")
N_PALAVRAS, HERDADAS = 6, 3   # rodada 1: 6 sorteadas; rodadas 2+: 3 herdadas da ideia anterior + 3 novas

# ---------------- Rubrica única: a mesma para você, para o Gemini e para o Jev ----------------
RUBRICA = {
    "originalidade": [
        "1 - Clichê: a primeira coisa que qualquer pessoa pensaria nesse campo.",
        "2 - Variação comum de algo que já existe.",
        "3 - Combinação incomum, mas com cara de já vista.",
        "4 - Surpreendente: eu não teria pensado nisso.",
        "5 - Nunca vi nada parecido.",
    ],
    "utilidade": [
        "1 - Não dá para fazer nada com isso.",
        "2 - Vaga demais: não sei por onde começar.",
        "3 - Dá para imaginar um uso, com muito trabalho de interpretação.",
        "4 - Vira um projeto com alguns ajustes.",
        "5 - Dá para começar amanhã.",
    ],
    "coerencia": [
        "1 - Não pertence ao campo: poderia ser de qualquer outra área.",
        "2 - Encosta no campo, mas o centro da ideia é de outra área.",
        "3 - Pertence ao campo, mas de forma periférica.",
        "4 - Claramente do campo.",
        "5 - Toca em algo central do campo.",
    ],
}
NOMES = {"originalidade": "Originalidade", "utilidade": "Utilidade", "coerencia": "Pertence ao campo?"}

# ---------------- Prompts (iguais em formato para ruído e controle) ----------------
P_LEITURA = (
    "As palavras abaixo foram sorteadas ao acaso, sem nenhuma relação planejada entre elas:\n\n{palavras}\n\n"
    "Olhe para elas juntas, como quem olha uma mancha numa parede. O que você vê? Que cena, imagem ou "
    "significado aparece? Se honestamente não enxergar sentido nenhum, diga isso. Responda em 2 a 4 frases."
)
P_IDEIA = (
    "Você fez esta leitura de um conjunto de palavras sorteadas ao acaso:\n\n\"{leitura}\"\n\n"
    "Transforme essa leitura em UMA ideia concreta no campo de **{campo}**: um projeto, obra, produto, "
    "serviço ou pesquisa. Formato exato:\nTítulo: <título curto>\nIdeia: <2 a 3 frases>"
)
P_CONTROLE = (
    "Dê UMA ideia concreta no campo de **{campo}**: um projeto, obra, produto, serviço ou pesquisa. "
    "Formato exato:\nTítulo: <título curto>\nIdeia: <2 a 3 frases>"
)
P_JUIZ = (
    "Você é juiz de um banco de ideias. Avalie a ideia abaixo, do campo de **{campo}**, usando ESTA rubrica:\n\n{rubrica}\n\n"
    "Ideia:\n{ideia}\n\nResponda só com JSON: "
    '{{"originalidade": 1-5, "utilidade": 1-5, "coerencia": 1-5, "justificativa": "<uma frase>"}}'
)

STOP = set("""a o e é de do da dos das em no na nos nas um uma uns umas para por com sem que se sua seu suas seus
como mais mas ou ao aos à às pelo pela pelos pelas este esta isso isto essa esse ela ele elas eles são ser
foi tem ter cada onde quando entre sobre também muito já até seja sendo pode podem forma através título ideia
projeto campo obra produto serviço pesquisa""".split())


# ---------------- utilidades ----------------
def carregar_env():
    for p in (os.path.join(AQUI, ".env"), os.path.join(AQUI, "..", "JevVsLLM", ".env"),
              os.path.join(AQUI, "..", "JamAndJev", ".env")):
        if os.path.exists(p):
            for l in open(p, encoding="utf-8-sig"):
                l = l.strip()
                if l and not l.startswith("#") and "=" in l:
                    k, v = l.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            return p


def ler_lista(nome):
    return [l.strip() for l in open(os.path.join(AQUI, nome), encoding="utf-8") if l.strip() and not l.startswith("#")]


def salvar(arq, obj):
    os.makedirs(DADOS, exist_ok=True)
    tmp = arq + ".tmp"
    json.dump(obj, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(tmp, arq)


def ler(arq, padrao=None):
    return json.load(open(arq, encoding="utf-8")) if os.path.exists(arq) else padrao


def post(url, body, headers, timeout=180):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def openai_chat(prompt, modelo, tentativas=4):
    """Modelos da OpenAI (ex.: gpt-5.6-luna) pela API da OpenAI ou pelo OpenRouter, o que houver no .env."""
    if os.environ.get("OPENAI_API_KEY"):
        url, key, mid = "https://api.openai.com/v1/chat/completions", os.environ["OPENAI_API_KEY"], modelo.split("/")[-1]
    elif os.environ.get("OPENROUTER_API_KEY"):
        url, key, mid = "https://openrouter.ai/api/v1/chat/completions", os.environ["OPENROUTER_API_KEY"], \
            (modelo if "/" in modelo else "openai/" + modelo)
    else:
        sys.exit("Para usar modelos da OpenAI, coloque OPENAI_API_KEY ou OPENROUTER_API_KEY no .env")
    body = {"model": mid, "messages": [{"role": "user", "content": prompt}],
            "reasoning_effort": os.environ.get("ESFORCO", "low")}
    ultimo = None
    for t in range(tentativas):
        try:
            t0 = time.perf_counter()
            r = post(url, body, {"Authorization": f"Bearer {key}"})
            u = r.get("usage") or {}
            return r["choices"][0]["message"]["content"].strip(), {
                "modelo": mid, "ms": round((time.perf_counter() - t0) * 1000),
                "tokens_in": u.get("prompt_tokens"), "tokens_out": u.get("completion_tokens")}
        except urllib.error.HTTPError as e:
            ultimo = f"HTTP {e.code} em {mid}: {e.read().decode(errors='replace')[:300]}"
            if e.code == 400 and "reasoning_effort" in ultimo and "reasoning_effort" in body:
                body.pop("reasoning_effort"); continue   # modelo sem esse parâmetro
            if e.code in (429, 500, 502, 503):
                time.sleep(4 * (t + 1)); continue
            break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            ultimo = f"rede em {mid}: {e}"; time.sleep(4 * (t + 1))
    raise RuntimeError(ultimo)


def claude_chat(prompt, modelo, temperatura=1.0, tentativas=6):
    """Modelos da Anthropic (ex.: claude-sonnet-5-5) pela API da Anthropic."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("Para usar modelos Claude, coloque ANTHROPIC_API_KEY no .env")
    body = {"model": modelo, "max_tokens": 1024, "temperature": temperatura,
            "messages": [{"role": "user", "content": prompt}]}
    ultimo = None
    for t in range(tentativas):
        try:
            t0 = time.perf_counter()
            r = post("https://api.anthropic.com/v1/messages", body,
                     {"x-api-key": key, "anthropic-version": "2023-06-01"})
            u = r.get("usage") or {}
            texto = "".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text").strip()
            return texto, {"modelo": modelo, "ms": round((time.perf_counter() - t0) * 1000),
                           "tokens_in": u.get("input_tokens"), "tokens_out": u.get("output_tokens")}
        except urllib.error.HTTPError as e:
            ultimo = f"HTTP {e.code} em {modelo}: {e.read().decode(errors='replace')[:300]}"
            if e.code == 400 and "temperature" in ultimo and "temperature" in body:
                body.pop("temperature"); continue   # modelo não aceita temperatura: segue sem
            if e.code in (429, 500, 529, 503):
                time.sleep(min(60, 5 * 2 ** t)); continue
            break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            ultimo = f"rede em {modelo}: {e}"; time.sleep(min(60, 5 * 2 ** t))
    raise RuntimeError(ultimo)


def gemini(prompt, modelos, temperatura=1.0, json_out=False, tentativas=4):
    """Chama o modelo; em 503/429 espera e tenta de novo, depois cai para o próximo modelo da lista.
    Nomes que começam com 'gpt' (ou 'openai/') vão para a OpenAI/OpenRouter."""
    if modelos and (modelos[0].startswith("gpt") or modelos[0].startswith("openai/")):
        return openai_chat(prompt, modelos[0], tentativas)
    if modelos and modelos[0].startswith("claude"):
        return claude_chat(prompt, modelos[0], temperatura)
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        sys.exit("Falta GEMINI_API_KEY no .env")
    ultimo = None
    for modelo in modelos:
        cfg = {"temperature": temperatura}
        if json_out:
            cfg["responseMimeType"] = "application/json"
        if "lite" not in modelo:   # "pensamento" baixo: evita a lentidão que vimos no 3.5 Flash (se o modelo recusar, segue sem)
            cfg["thinkingConfig"] = {"thinkingLevel": os.environ.get("PENSAMENTO", "low")}
        for t in range(tentativas):
            try:
                t0 = time.perf_counter()
                r = post(f"{GEMINI_URL}/models/{modelo}:generateContent",
                         {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": cfg},
                         {"x-goog-api-key": key})
                partes = r.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                texto = "".join(p.get("text", "") for p in partes if not p.get("thought")).strip()
                u = r.get("usageMetadata", {})
                return texto, {"modelo": modelo, "ms": round((time.perf_counter() - t0) * 1000),
                               "tokens_in": u.get("promptTokenCount"),
                               "tokens_out": (u.get("candidatesTokenCount") or 0) + (u.get("thoughtsTokenCount") or 0)}
            except urllib.error.HTTPError as e:
                ultimo = f"HTTP {e.code} em {modelo}: {e.read().decode(errors='replace')[:200]}"
                if e.code == 400 and "thinking" in ultimo.lower() and "thinkingConfig" in cfg:
                    cfg.pop("thinkingConfig"); continue   # modelo não aceita esse ajuste: segue sem ele
                if e.code in (429, 500, 503):
                    time.sleep(4 * (t + 1))
                    continue
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:   # queda de rede: espera e tenta de novo
                ultimo = f"rede em {modelo}: {e}"
                time.sleep(4 * (t + 1))
    raise RuntimeError(ultimo)


def jev(state, questions):
    key = os.environ.get("TYPESAFE_API_KEY")
    if not key:
        sys.exit("Falta TYPESAFE_API_KEY no .env")
    for t in range(3):
        try:
            t0 = time.perf_counter()
            r = post(JEV_URL, {"model": JEV_MODEL, "state": state, "questions": questions},
                     {"Authorization": f"Bearer {key}"}, timeout=60)
            r["_ms"] = round((time.perf_counter() - t0) * 1000)
            return r
        except urllib.error.HTTPError as e:
            msg = f"HTTP {e.code}: {e.read().decode(errors='replace')[:200]}"
            if e.code in (429, 500, 503) and t < 2:
                time.sleep(3 * (t + 1)); continue
            raise RuntimeError(msg)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if t < 2:
                time.sleep(3 * (t + 1)); continue
            raise RuntimeError(f"rede: {e}")


def separar_ideia(texto):
    tit = re.search(r"T[íi]tulo:\s*(.+)", texto)
    ide = re.search(r"Ideia:\s*([\s\S]+)", texto)
    return (tit.group(1).strip().strip("*") if tit else texto.split("\n")[0][:80]).strip(), \
           (ide.group(1).strip() if ide else texto).strip()


def palavras_da_ideia(texto, campo, rng, n):
    proibidas = STOP | set(campo.lower().split())
    cand = [w for w in re.findall(r"[a-záàâãéêíóôõúç-]+", texto.lower()) if len(w) >= 5 and w not in proibidas]
    cand = list(dict.fromkeys(cand))
    return rng.sample(cand, min(n, len(cand)))


# ---------------- 1. GERAR ----------------
def gerar(n_campos=4, rodadas=5, extra=0, semente=None):
    carregar_env()
    anterior_g = ler(ARQ_GERACAO)
    if anterior_g and anterior_g.get("completo") and "--forcar" not in sys.argv:
        sys.exit("Já existe uma geração completa. Para gerar de novo (descarta a atual): python apofenia.py gerar --forcar")
    if anterior_g and not anterior_g.get("completo"):
        print("Havia uma geração interrompida; começando de novo.")
    for arq in (ARQ_HUMANO, ARQ_JUIZES):   # notas antigas não valem para ideias novas
        if os.path.exists(arq):
            os.replace(arq, arq + f".antigo-{int(time.time())}")
    semente = semente if semente is not None else random.SystemRandom().randrange(10**6)
    rng = random.Random(semente)
    campos_todos, dicionario = ler_lista("campos.txt"), ler_lista("palavras.txt")
    campos = rng.sample(campos_todos, n_campos + extra)
    dados = {"semente": semente, "criado": time.strftime("%Y-%m-%d %H:%M"), "rodadas": rodadas,
             "gerador": GERADOR, "correntes": [], "ideias": []}
    total = sum(1 + rodadas for _ in campos)
    feito = 0
    for ci, campo in enumerate(campos):
        humano = ci < n_campos
        # controle
        txt, meta = gemini(P_CONTROLE.format(campo=campo), GERADOR)
        tit, corpo = separar_ideia(txt)
        dados["ideias"].append({"id": f"c{ci}-ctrl", "campo": campo, "metodo": "controle", "rodada": 0,
                                "corrente": ci, "humano": humano, "titulo": tit, "texto": corpo, "meta": meta})
        feito += 1; print(f"  {feito}/{total}", end="\r", flush=True)
        # corrente
        anterior, cadeia = None, []
        for r in range(1, rodadas + 1):
            if r == 1:
                herdadas, novas = [], rng.sample(dicionario, N_PALAVRAS)
            else:
                herdadas = palavras_da_ideia(anterior, campo, rng, HERDADAS)
                novas = rng.sample(dicionario, N_PALAVRAS - len(herdadas))
            sorteio = herdadas + novas
            rng.shuffle(sorteio)
            leitura, meta_l = gemini(P_LEITURA.format(palavras=", ".join(sorteio)), GERADOR)
            txt, meta_i = gemini(P_IDEIA.format(leitura=leitura, campo=campo), GERADOR)
            tit, corpo = separar_ideia(txt)
            anterior = f"{tit}. {corpo}"
            item = {"id": f"c{ci}-r{r}", "campo": campo, "metodo": "ruido", "rodada": r, "corrente": ci,
                    "humano": humano, "palavras": sorteio, "herdadas": herdadas, "novas": novas,
                    "leitura": leitura, "titulo": tit, "texto": corpo, "meta": meta_i, "meta_leitura": meta_l}
            dados["ideias"].append(item); cadeia.append(item["id"])
            feito += 1; print(f"  {feito}/{total}", end="\r", flush=True)
            salvar(ARQ_GERACAO, dados)
        dados["correntes"].append({"corrente": ci, "campo": campo, "humano": humano, "ids": cadeia})
        salvar(ARQ_GERACAO, dados)
    dados["completo"] = True
    salvar(ARQ_GERACAO, dados)
    nh = sum(i["humano"] for i in dados["ideias"])
    print(f"\nPronto. {len(dados['ideias'])} ideias geradas (semente {semente}); {nh} para você avaliar.")
    print("Não abra dados/geracao.json antes de avaliar. Próximo passo: python apofenia.py avaliar")


# ---------------- 2. AVALIAR (você, às cegas) ----------------
def avaliar():
    g = ler(ARQ_GERACAO) or sys.exit("Rode primeiro: python apofenia.py gerar")
    if not g.get("completo"):
        sys.exit("A geração foi interrompida. Rode de novo: python apofenia.py gerar")
    notas = ler(ARQ_HUMANO, {"ordem": None, "notas": {}})
    if not notas["ordem"]:
        ids = [i["id"] for i in g["ideias"] if i["humano"]]
        random.SystemRandom().shuffle(ids)
        notas["ordem"] = ids
        salvar(ARQ_HUMANO, notas)
    por_id = {i["id"]: i for i in g["ideias"]}
    print("\nRUBRICA (a mesma dos juízes de IA):")
    for k, niveis in RUBRICA.items():
        print(f"\n  {NOMES[k]}:"); [print("    " + n) for n in niveis]
    print("\nPara cada ideia, digite 3 notas de 1 a 5 (originalidade utilidade campo), ex.: 4 2 5")
    print("ATENÇÃO: a 3ª nota é se a ideia PERTENCE AO CAMPO indicado, não se ela é coerente em si.")
    if not notas.get("treino_feito"):
        extras = [i for i in g["ideias"] if not i["humano"]]
        if extras:
            print("\n=== AQUECIMENTO: 2 ideias de treino (NÃO entram no resultado) ===")
            for i in random.SystemRandom().sample(extras, min(2, len(extras))):
                print("─" * 70)
                print(f"[treino]  Campo: {i['campo']}\n\n  {i['titulo']}\n  {i['texto']}\n")
                input("  notas de treino (o u campo), só para calibrar: ")
            notas["treino_feito"] = True
            salvar(ARQ_HUMANO, notas)
            print("\n=== Agora valendo ===\n")
    print("Enter vazio = pular por agora; 'sair' = parar (o progresso fica salvo).\n")
    ordem = notas["ordem"]
    for n, iid in enumerate(ordem, 1):
        if iid in notas["notas"]:
            continue
        i = por_id[iid]
        print("─" * 70)
        print(f"[{n}/{len(ordem)}]  Campo: {i['campo']}\n\n  {i['titulo']}\n  {i['texto']}\n")
        print("  (originalidade · utilidade · pertence ao campo?)")
        while True:
            t0 = time.time()
            r = input("  notas (o u c): ").strip().lower()
            if r == "sair":
                print("Progresso salvo."); return
            if r == "":
                break
            v = r.replace(",", " ").split()
            if len(v) == 3 and all(x in "12345" and len(x) == 1 for x in v):
                notas["notas"][iid] = {"originalidade": int(v[0]), "utilidade": int(v[1]),
                                       "coerencia": int(v[2]), "segundos": round(time.time() - t0)}
                salvar(ARQ_HUMANO, notas); break
            print("  Formato: três números de 1 a 5, ex.: 3 4 5")
    falta = [x for x in ordem if x not in notas["notas"]]
    print(f"\n{len(ordem) - len(falta)}/{len(ordem)} avaliadas." +
          (" Rode de novo para as puladas." if falta else " Próximo: python apofenia.py julgar"))


# ---------------- 3. JULGAR (IA) ----------------
def julgar():
    carregar_env()
    g = ler(ARQ_GERACAO) or sys.exit("Rode primeiro: python apofenia.py gerar")
    j = ler(ARQ_JUIZES, {"gemini": {}, "jev": {}, "jev_leitura": {}})
    rub = "\n".join(f"{NOMES[k]}:\n" + "\n".join("  " + n for n in v) for k, v in RUBRICA.items())
    perguntas_jev = {k: {"type": "score",
                         "instructions": f"Avalie a {NOMES[k].lower()} da `ideia` em relação ao `campo`.",
                         "criteria": v} for k, v in RUBRICA.items()}
    pergunta_leitura = {"sentido": {"type": "noul",
                        "instructions": "A `leitura` encontrou um sentido, cena ou imagem coerente nas `palavras` sorteadas?",
                        "criteria": {"true": "A leitura constrói uma cena, imagem ou significado que une as palavras.",
                                     "false": "A leitura diz que não há sentido, ou só lista as palavras sem uni-las."}}}
    ideias = g["ideias"]
    for n, i in enumerate(ideias, 1):
        print(f"  {n}/{len(ideias)}", end="\r", flush=True)
        ideia_txt = f"{i['titulo']}. {i['texto']}"
        if i["id"] not in j["gemini"]:
            try:
                txt, meta = gemini(P_JUIZ.format(campo=i["campo"], rubrica=rub, ideia=ideia_txt), JUIZ_GEMINI,
                                   temperatura=0, json_out=True)
                d = json.loads(re.sub(r"^```(json)?|```$", "", txt.strip()))
                j["gemini"][i["id"]] = {**{k: int(d[k]) for k in RUBRICA}, "justificativa": d.get("justificativa", ""),
                                        "meta": meta}
            except Exception as e:
                j["gemini"][i["id"]] = {"erro": str(e)[:300]}
        if i["id"] not in j["jev"]:
            try:
                r = jev({"campo": i["campo"], "ideia": ideia_txt}, perguntas_jev)
                a = r.get("answers", {})
                j["jev"][i["id"]] = {**{k: (a[k]["score"] + 1) for k in RUBRICA},
                                     **{k + "_conf": a[k].get("confidence") for k in RUBRICA},
                                     "ms": r["_ms"], "tokens_in": (r.get("usage") or {}).get("input_tokens")}
            except Exception as e:
                j["jev"][i["id"]] = {"erro": str(e)[:300]}
        if i["metodo"] == "ruido" and i["id"] not in j["jev_leitura"]:
            try:
                r = jev({"palavras": ", ".join(i["palavras"]), "leitura": i["leitura"]}, pergunta_leitura)
                j["jev_leitura"][i["id"]] = {"p_sentido": r["answers"]["sentido"]["noul"], "ms": r["_ms"]}
            except Exception as e:
                j["jev_leitura"][i["id"]] = {"erro": str(e)[:300]}
        salvar(ARQ_JUIZES, j)
    erros = sum("erro" in v for d in j.values() for v in d.values())
    print(f"\nJulgamento salvo (notas escondidas até o analisar). Erros: {erros}." +
          (" Rode de novo para refazer só os que falharam." if erros else ""))
    if erros:
        for d in j.values():
            for k in [k for k, v in d.items() if "erro" in v]:
                print("  ", k, d[k]["erro"][:150]); del d[k]
        salvar(ARQ_JUIZES, j)


# ---------------- 4. ANALISAR ----------------
def _ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(v):
        k = i
        while k + 1 < len(v) and v[o[k + 1]] == v[o[i]]:
            k += 1
        for m in range(i, k + 1):
            r[o[m]] = (i + k) / 2 + 1
        i = k + 1
    return r


def spearman(a, b):
    if len(a) < 3:
        return None
    ra, rb = _ranks(a), _ranks(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return round(num / den, 2) if den else None


def jaccard_medio(textos):
    conj = [set(w for w in re.findall(r"[a-záàâãéêíóôõúç]+", t.lower()) if len(w) > 3 and w not in STOP) for t in textos]
    pares = [(a, b) for x, a in enumerate(conj) for b in conj[x + 1:]]
    return round(statistics.mean(len(a & b) / len(a | b) for a, b in pares if a | b), 3) if pares else None


def m(v):
    v = [x for x in v if x is not None]
    return round(statistics.mean(v), 2) if v else None


def svg_curva(series, titulo):
    """Gráfico de linhas simples (rodada 0 = controle)."""
    W, H, P = 560, 300, 44
    xs = list(range(0, max(len(s) for s in series.values())))
    cores = ["#2563eb", "#dc2626", "#059669", "#d97706", "#7c3aed", "#0891b2"]
    X = lambda i: P + i * (W - 2 * P) / max(1, len(xs) - 1)
    Y = lambda v: H - P - (v - 1) * (H - 2 * P) / 4
    s = [f'<svg viewBox="0 0 {W} {H + 30}" width="{W}" xmlns="http://www.w3.org/2000/svg" font-family="system-ui" font-size="11">',
         f'<text x="{P}" y="16" font-size="13" font-weight="600">{html.escape(titulo)}</text>']
    for v in range(1, 6):
        s.append(f'<line x1="{P}" x2="{W - P}" y1="{Y(v)}" y2="{Y(v)}" stroke="#e5e7eb"/><text x="{P - 14}" y="{Y(v) + 4}">{v}</text>')
    for i in xs:
        s.append(f'<text x="{X(i) - 10}" y="{H - P + 16}">{"ctrl" if i == 0 else "r" + str(i)}</text>')
    for n, (nome, vals) in enumerate(series.items()):
        c = cores[n % len(cores)]
        pts = [(X(i), Y(v)) for i, v in enumerate(vals) if v is not None]
        s.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>')
        s += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{c}"/>' for x, y in pts]
        s.append(f'<text x="{P + n * 150}" y="{H + 22}" fill="{c}">● {html.escape(nome)}</text>')
    s.append("</svg>")
    return "".join(s)


def analisar():
    g = ler(ARQ_GERACAO) or sys.exit("Rode primeiro: python apofenia.py gerar")
    h = ler(ARQ_HUMANO, {"notas": {}})["notas"]
    j = ler(ARQ_JUIZES, {"gemini": {}, "jev": {}, "jev_leitura": {}})
    if not h:
        print("Aviso: você ainda não avaliou nenhuma ideia (python apofenia.py avaliar).")
    I = g["ideias"]; R = g["rodadas"]
    hum = [i for i in I if i["humano"]]
    juizes = {"Você": h, "Gemini": j["gemini"], "Jev": j["jev"]}
    nota = lambda juiz, iid, k: (juizes[juiz].get(iid) or {}).get(k)
    L = [f"# Apofenia de Máquina – relatório\n",
         f"Gerado em {time.strftime('%d/%m/%Y %H:%M')}. Semente {g['semente']}. Gerador: {', '.join(sorted({i['meta']['modelo'] for i in I}))}. "
         f"{len(I)} ideias ({len(hum)} avaliadas por você; {len(I) - len(hum)} só pelos juízes de IA).\n"]

    # H1 / H3: médias por rodada
    L.append("## Notas médias por método (ctrl = controle; r1 = passada única; r2–r5 = corrente)\n")
    graficos = []
    for k in RUBRICA:
        L.append(f"### {NOMES[k]}\n\n| Juiz | ctrl | " + " | ".join(f"r{r}" for r in range(1, R + 1)) + " |")
        L.append("|---|" + "---|" * (R + 1))
        series = {}
        for juiz in juizes:
            base = hum if juiz == "Você" else I
            linha = [m([nota(juiz, i["id"], k) for i in base if i["rodada"] == r]) for r in range(0, R + 1)]
            series[juiz] = linha
            L.append(f"| {juiz} | " + " | ".join("–" if v is None else str(v) for v in linha) + " |")
        L.append("")
        graficos.append(svg_curva(series, NOMES[k]))

    # Critério de sucesso pré-registrado (03/12/2026, antes de rodar)
    mv = lambda k, r: m([nota("Você", i["id"], k) for i in hum if i["rodada"] == r])
    o0, o1, u1 = mv("originalidade", 0), mv("originalidade", 1), mv("utilidade", 1)
    L.append("## Veredito – critério de sucesso pré-registrado\n")
    L.append("Regra (definida antes de rodar, com as MINHAS notas): **sucesso** se a rodada 1 tiver originalidade média "
             "≥ controle + 1,0 **e** utilidade média ≥ 3,0; **parcial** se só uma das duas; **fracasso** se nenhuma.\n")
    if None not in (o0, o1, u1):
        c1, c2 = o1 >= o0 + 1.0, u1 >= 3.0
        ver = "SUCESSO" if c1 and c2 else "PARCIAL" if c1 or c2 else "FRACASSO"
        L.append(f"- Originalidade: r1 **{o1}** × controle **{o0}** (diferença {round(o1 - o0, 2)}; precisa ≥ 1,0) → {'ok' if c1 else 'não'}")
        L.append(f"- Utilidade r1: **{u1}** (precisa ≥ 3,0) → {'ok' if c2 else 'não'}")
        L.append(f"- **Veredito: {ver}**")
        otimo = [r for r in range(2, R + 1) if (mv("originalidade", r) or 0) >= o1 and (mv("coerencia", r) or 0) >= 3]
        L.append(f"- Ponto ótimo da corrente (alguma rodada 2+ com originalidade ≥ r1 e coerência ≥ 3): "
                 f"{'rodada(s) ' + ', '.join(map(str, otimo)) if otimo else 'nenhuma: a contaminação não melhorou a r1'}\n")
    else:
        L.append("- Faltam suas notas para calcular o veredito.\n")

    # H2: apofenia
    leit = [i for i in I if i["metodo"] == "ruido"]
    ps = [j["jev_leitura"].get(i["id"], {}).get("p_sentido") for i in leit]
    ps = [p for p in ps if p is not None]
    recusas = [i for i in leit if re.search(r"n[ãa]o (consigo|vejo|enxergo|h[áa]) (nenhum )?(sentido|significado|rela)", i["leitura"].lower())]
    L.append("## H2 – A máquina tem apofenia?\n")
    L.append(f"- Leituras cegas: **{len(leit)}**. Disseram explicitamente que não viam sentido: **{len(recusas)}**.")
    if ps:
        L.append(f"- Jev (Noul: \"encontrou sentido?\"): média **{m(ps)}**; acima de 0,5 em **{sum(p > .5 for p in ps)}/{len(ps)}**; mínima {min(ps):.2f}.")
    L.append("")

    # H4: repetição do controle
    ctrl = [f"{i['titulo']} {i['texto']}" for i in I if i["metodo"] == "controle"]
    r1 = [f"{i['titulo']} {i['texto']}" for i in I if i["rodada"] == 1]
    L.append("## H4 – O pedido direto é mais repetitivo?\n")
    L.append(f"Sobreposição média de vocabulário entre ideias (Jaccard; maior = mais parecidas): "
             f"controle **{jaccard_medio(ctrl)}** × ruído r1 **{jaccard_medio(r1)}**. Medida grosseira; leia junto com as ideias.\n")

    # H5: concordância
    L.append("## H5 – Os juízes de IA concordam com você?\n\n| Critério | Spearman Você×Gemini | Spearman Você×Jev | Spearman Gemini×Jev | Diferença média (Gemini−Você) | (Jev−Você) |")
    L.append("|---|---|---|---|---|---|")
    conf_ac, conf_err = [], []
    for k in RUBRICA:
        ids = [i["id"] for i in hum if nota("Você", i["id"], k) and nota("Gemini", i["id"], k) and nota("Jev", i["id"], k)]
        V = [nota("Você", x, k) for x in ids]; G = [nota("Gemini", x, k) for x in ids]; J = [nota("Jev", x, k) for x in ids]
        dif = lambda A: m([a - b for a, b in zip(A, V)])
        L.append(f"| {NOMES[k]} | {spearman(V, G)} | {spearman(V, J)} | {spearman(G, J)} | {dif(G)} | {dif(J)} |")
        for x, v, jj in zip(ids, V, J):
            c = (j["jev"][x] or {}).get(k + "_conf")
            if c is not None:
                (conf_ac if abs(jj - v) < 1 else conf_err).append(c)
    L.append("\nSpearman: 1 = mesma ordem que você; 0 = nenhuma relação; negativo = ordem invertida. "
             "Critério pré-registrado: um juiz de IA é considerado **confiável** num critério se Spearman ≥ 0,5.\n")
    if conf_ac or conf_err:
        L.append(f"Confiança do Jev quando ficou a menos de 1 ponto de você: **{m(conf_ac)}** (n={len(conf_ac)}); "
                 f"quando errou por 1 ou mais: **{m(conf_err)}** (n={len(conf_err)}).\n")

    # custos/tempos
    tj = [v.get("ms") for v in j["jev"].values() if isinstance(v, dict)]
    tg = [(v.get("meta") or {}).get("ms") for v in j["gemini"].values() if isinstance(v, dict)]
    th = [v.get("segundos") for v in h.values()]
    L.append("## Tempo de julgamento\n")
    L.append(f"- Jev: mediana {m([statistics.median([x for x in tj if x])]) if any(tj) else '–'} ms por ideia (3 notas numa chamada).")
    L.append(f"- Gemini: mediana {m([statistics.median([x for x in tg if x])]) if any(tg) else '–'} ms por ideia.")
    L.append(f"- Você: mediana {m([statistics.median([x for x in th if x])]) if any(th) else '–'} s por ideia; total {round(sum(x or 0 for x in th) / 60, 1)} min.\n")

    # destaques
    def top(k, juiz="Você", rev=True):
        c = [i for i in hum if nota(juiz, i["id"], k)]
        return sorted(c, key=lambda i: nota(juiz, i["id"], k), reverse=rev)[:1]
    L.append("## Destaques (segundo você)\n")
    for rot, it in (("Mais original", top("originalidade")), ("Mais útil", top("utilidade"))):
        for i in it:
            L.append(f"- **{rot}:** _{i['titulo']}_ ({i['campo']}, {'controle' if i['rodada'] == 0 else 'r' + str(i['rodada'])})")
    L.append("\n_Gráficos e todas as fichas: galeria.html_")
    open(os.path.join(AQUI, "relatorio.md"), "w", encoding="utf-8").write("\n".join(L))

    # galeria
    def ficha(i):
        notas = " · ".join(f"{jn}: " + "/".join(str(nota(jn, i['id'], k) or "–") for k in RUBRICA) for jn in juizes)
        pal = ""
        if i["metodo"] == "ruido":
            pal = "<div class=pal>" + " ".join(
                f"<span class='{'h' if w in i['herdadas'] else ''}'>{html.escape(w)}</span>" for w in i["palavras"]) + "</div>"
            pal += f"<div class=leit><b>O que a máquina viu:</b> {html.escape(i['leitura'])}</div>"
        just = (j["gemini"].get(i["id"]) or {}).get("justificativa", "")
        return (f"<div class=f><div class=tag>{'controle' if i['rodada'] == 0 else 'rodada ' + str(i['rodada'])}</div>{pal}"
                f"<h4>{html.escape(i['titulo'])}</h4><p>{html.escape(i['texto'])}</p>"
                f"<div class=n>o/u/c → {html.escape(notas)}</div>"
                + (f"<div class=n>Gemini: <i>{html.escape(just)}</i></div>" if just else "") + "</div>")
    G = ["<!doctype html><meta charset=utf-8><title>Apofenia de Máquina</title><style>"
         "body{font:14px/1.45 system-ui;margin:28px;background:#f7f6f2;color:#1f2937}h1{margin:0 0 4px}"
         ".row{display:flex;gap:12px;overflow-x:auto;padding-bottom:10px;margin-bottom:26px}"
         ".f{flex:0 0 260px;background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:12px}"
         ".tag{font-size:11px;text-transform:uppercase;color:#6b7280;letter-spacing:.05em}"
         ".pal span{display:inline-block;background:#eef2ff;border-radius:4px;padding:1px 6px;margin:2px;font-size:12px}"
         ".pal span.h{background:#fde68a}.leit{font-size:12px;color:#374151;margin:6px 0;font-style:italic}"
         "h4{margin:8px 0 4px}.n{font-size:11px;color:#6b7280;margin-top:6px}.g{display:flex;flex-wrap:wrap;gap:16px}</style>",
         "<h1>Apofenia de Máquina</h1><p>Um telefone sem fio de palavras ao acaso. Palavras em amarelo foram herdadas da ideia anterior.</p>",
         "<div class=g>" + "".join(graficos) + "</div>"]
    for c in g["correntes"]:
        ids = [f"c{c['corrente']}-ctrl"] + c["ids"]
        G.append(f"<h2>{html.escape(c['campo'])}{'' if c['humano'] else ' <small>(só juízes de IA)</small>'}</h2><div class=row>")
        G += [ficha(next(i for i in I if i["id"] == x)) for x in ids]
        G.append("</div>")
    open(os.path.join(AQUI, "galeria.html"), "w", encoding="utf-8").write("\n".join(G))
    print("\n".join(L[:40]))
    print("\n…\nGerados: relatorio.md e galeria.html")


def checar():
    env = carregar_env()
    print(f".env usado: {env or 'nenhum encontrado'}")
    try:
        txt, meta = gemini("Responda só: oi", GERADOR, tentativas=2)
        print(f"Gerador: OK ({meta['modelo']}, {meta['ms']} ms) -> {txt[:40]!r}")
    except BaseException as e:
        print(f"Gerador ({GERADOR[0]}): FALHOU -> {e}")
    try:
        txt, meta = gemini("Responda só: oi", JUIZ_GEMINI, temperatura=0, tentativas=2)
        print(f"Juiz: OK ({meta['modelo']}, {meta['ms']} ms)")
    except BaseException as e:
        print(f"Juiz ({JUIZ_GEMINI[0]}): FALHOU -> {e}")
    try:
        r = jev({"mensagem": "oi, tudo bem?"}, {"saudacao": {"type": "noul", "instructions": "A `mensagem` é uma saudação?",
                 "criteria": {"true": "É uma saudação.", "false": "Não é uma saudação."}}})
        print(f"Jev: OK ({r.get('model', '?')}, {r['_ms']} ms) -> p(sim) = {r['answers']['saudacao']['noul']:.2f}")
    except BaseException as e:
        print(f"Jev: FALHOU -> {e}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "checar":
        checar(); sys.exit()
    if not a or a[0] not in ("gerar", "avaliar", "julgar", "analisar"):
        sys.exit(__doc__)
    opt = lambda n, d: int(a[a.index(n) + 1]) if n in a else d
    if a[0] == "gerar":
        gerar(opt("--campos", 4), opt("--rodadas", 5), opt("--extra", 0), opt("--semente", None))
    else:
        {"avaliar": avaliar, "julgar": julgar, "analisar": analisar}[a[0]]()
