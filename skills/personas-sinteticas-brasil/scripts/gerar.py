#!/usr/bin/env python3
"""Gera pessoas sintéticas brasileiras. Só biblioteca padrão, sem rede.

  gerar.py dados 200 --saida pessoas.json [--extremos] [--extra ...]
  gerar.py painel 6 --idade 25-45 --saida personas.json

Pesos oficiais x estimados: ver references/fontes.md.
"""
import argparse, csv, io, json, random, re, sys, unicodedata
from bisect import bisect
from datetime import date, timedelta
from itertools import accumulate

# ---------- pesos ----------
# (idade_min, idade_max): (homens, mulheres) - Censo 2022
IDADES = {
    (0, 4): (6461689, 6243171), (5, 9): (7011282, 6738158), (10, 14): (6992746, 6682215),
    (15, 19): (7317515, 7058427), (20, 24): (7767306, 7699157), (25, 29): (7627458, 7842265),
    (30, 34): (7537285, 7935832), (35, 39): (7827333, 8345458), (40, 44): (7781059, 8291111),
    (45, 49): (6549109, 7091003), (50, 54): (6014391, 6584190), (55, 59): (5419505, 6149601),
    (60, 64): (4605834, 5338555), (65, 69): (3588052, 4288180), (70, 90): (6031867, 8261002),
}
# UF: (população Censo 2022, região, cidades com DDD)
UFS = {
    "SP": (44411238, "SE", "São Paulo 11|Campinas 19|Ribeirão Preto 16|Santos 13|Sorocaba 15|São José dos Campos 12"),
    "MG": (20539989, "SE", "Belo Horizonte 31|Uberlândia 34|Juiz de Fora 32|Montes Claros 38"),
    "RJ": (16055174, "SE", "Rio de Janeiro 21|Niterói 21|Campos dos Goytacazes 22|Volta Redonda 24"),
    "BA": (14141626, "NE", "Salvador 71|Feira de Santana 75|Vitória da Conquista 77"),
    "PR": (11444380, "S", "Curitiba 41|Londrina 43|Maringá 44|Cascavel 45"),
    "RS": (10882965, "S", "Porto Alegre 51|Caxias do Sul 54|Pelotas 53|Santa Maria 55"),
    "PE": (9058931, "NE", "Recife 81|Caruaru 81|Petrolina 87"),
    "CE": (8794957, "NE", "Fortaleza 85|Juazeiro do Norte 88|Sobral 88"),
    "PA": (8120131, "N", "Belém 91|Santarém 93|Marabá 94"),
    "SC": (7610361, "S", "Florianópolis 48|Joinville 47|Chapecó 49"),
    "GO": (7056495, "CO", "Goiânia 62|Anápolis 62|Rio Verde 64"),
    "MA": (6776699, "NE", "São Luís 98|Imperatriz 99"),
    "PB": (3974687, "NE", "João Pessoa 83|Campina Grande 83"),
    "AM": (3941613, "N", "Manaus 92|Parintins 92"),
    "ES": (3833712, "SE", "Vitória 27|Vila Velha 27|Cachoeiro de Itapemirim 28"),
    "MT": (3658649, "CO", "Cuiabá 65|Rondonópolis 66"),
    "RN": (3302729, "NE", "Natal 84|Mossoró 84"),
    "PI": (3271199, "NE", "Teresina 86|Picos 89"),
    "AL": (3127683, "NE", "Maceió 82|Arapiraca 82"),
    "DF": (2817381, "CO", "Brasília 61"),
    "MS": (2757013, "CO", "Campo Grande 67|Dourados 67"),
    "SE": (2210004, "NE", "Aracaju 79|Itabaiana 79"),
    "RO": (1581196, "N", "Porto Velho 69|Ji-Paraná 69"),
    "TO": (1511460, "N", "Palmas 63|Araguaína 63"),
    "AC": (830018, "N", "Rio Branco 68|Cruzeiro do Sul 68"),
    "AP": (733759, "N", "Macapá 96|Santana 96"),
    "RR": (636707, "N", "Boa Vista 95"),
}
CLASSES = ["AB1", "B2", "C1", "C2", "DE"]
CLASSE_REGIAO = {  # Critério Brasil (ABEP 2022), % por região
    "SE": [10.0, 20.9, 24.2, 26.4, 18.5], "S": [9.3, 20.5, 25.3, 26.7, 18.2],
    "NE": [4.1, 9.2, 14.7, 25.7, 46.3], "CO": [10.7, 18.3, 22.3, 27.6, 21.1],
    "N": [3.7, 9.6, 15.7, 26.9, 44.1],
}
ESCOLAS = ["Fundamental incompleto", "Fundamental completo", "Médio completo", "Superior completo"]
ALVO_ESCOLA = [35.2, 14.0, 32.3, 18.4]  # Censo 2022, 25 anos ou mais
# Afinidades (ESTIMATIVA): só dão a direção; o total é calibrado para bater com ALVO_ESCOLA.
AF_IDADE = [(24, [.2, 1.4, 1.7, .35]), (34, [.35, .9, 1.35, 1.25]), (44, [.65, 1, 1.15, 1.25]),
            (54, [1.1, 1.1, .95, .9]), (64, [1.5, 1.05, .75, .75]), (200, [2.2, .8, .5, .6])]
AF_CLASSE = {"AB1": [.15, .35, .8, 4.5], "B2": [.4, .7, 1.15, 2.2], "C1": [.7, .95, 1.25, 1],
             "C2": [1.05, 1.1, 1.1, .5], "DE": [1.6, 1.15, .75, .15]}
AF_SEXO = {"M": .77, "F": 1.27}  # superior completo: 15,8% homens x 20,7% mulheres
ALVO_IPHONE = .22  # StatCounter jul/2026
AF_IPHONE = {"AB1": 3, "B2": 1.8, "C1": 1, "C2": .55, "DE": .3}  # ESTIMATIVA, calibrada

NOMES = {  # (nascidos até, homens, mulheres)
    1964: ("José Antônio João Francisco Carlos Luiz Paulo Pedro Sebastião Manoel Geraldo Raimundo Jorge Osvaldo Benedito",
           "Maria Ana Antônia Francisca Terezinha Vera Lúcia Aparecida Sônia Neusa Marlene Rita Conceição Ivone Zélia"),
    1984: ("Marcos Paulo Carlos José Luiz Marcelo Fábio Roberto Sérgio Ricardo Alexandre Rogério Edson Cláudio Wagner Anderson",
           "Adriana Márcia Ana Maria Patrícia Sandra Cláudia Simone Luciana Cristiane Andréia Rosângela Elaine Fernanda Renata Denise"),
    1999: ("Lucas Rafael Felipe Bruno Diego Thiago Rodrigo Gustavo Leonardo Guilherme Wesley Jonathan Vinícius Danilo Caio Renan",
           "Juliana Camila Amanda Bruna Jéssica Letícia Aline Larissa Priscila Vanessa Natália Tatiane Bianca Raquel Débora Thaís"),
    9999: ("Gabriel João Pedro Arthur Matheus Enzo Kauã Nicolas Miguel Davi Samuel Heitor Ryan Bernardo Luan Caíque",
           "Maria Vitória Júlia Beatriz Ana Yasmin Sofia Isabela Helena Alice Laura Lorena Emanuelly Kamilly Rayssa Manuela"),
}
SOBRENOMES = ("Silva Santos Oliveira Souza Lima Pereira Ferreira Costa Rodrigues Almeida Nascimento Alves Carvalho Araújo "
              "Ribeiro Gomes Martins Rocha Barbosa Dias Moreira Nunes Vieira Cardoso Teixeira Correia Cavalcante Monteiro "
              "Freitas Batista Campos Moura Ramos Pinto Lopes Fernandes Azevedo Barros Sales Farias Nakamura Rossi Schmidt "
              "Bianchi Tavares Queiroz Macedo Assunção Brandão Guimarães").split()

# ---------- eixos do painel: sorteados sem olhar demografia, para não virar estereótipo ----------
TEMA = ["nunca ouviu falar", "já ouviu, não usa", "usa o básico", "usa bem", "domina"]
EIXOS = {
    "motivo": ["problema urgente", "melhorar algo que já faz", "curiosidade", "indicação de alguém",
               "obrigação (chefe, escola, família)", "comparando opções"],
    "trava": ["preço", "falta de tempo", "já se frustrou com algo parecido", "não confia em quem oferece",
              "já usa alternativa que serve", "não quer dar dados", "linguagem técnica afasta"],
    "uso": ["celular no transporte, sem som", "celular à noite, cansado", "computador no trabalho, interrompido",
            "celular com internet ruim", "computador em casa, com calma", "celular com uma mão só",
            "celular com fonte grande"],
}
# personalidade: também independe da demografia; poucas palavras, é tendência e não roteiro
JEITOS = ["toca antes de ler", "lê tudo antes de agir", "desconfia de promessa grande", "perde a paciência rápido",
          "insiste até funcionar", "pede ajuda em vez de procurar", "repara no visual primeiro",
          "quer número e prova", "evita mudar de hábito", "adora testar novidade", "fala na lata, com piada",
          "cala quando não gosta e só some"]


def sorteia(r, itens, pesos):
    ac = list(accumulate(pesos))
    return itens[min(bisect(ac, r.random() * ac[-1]), len(itens) - 1)]


def pesos_escola(m, idade, sexo, classe):
    ai = next(a for lim, a in AF_IDADE if idade <= lim)
    w = [m[i] * ai[i] * AF_CLASSE[classe][i] * (AF_SEXO[sexo] if i == 3 else 1) for i in range(4)]
    if idade < 21:
        w[3] = 0
    return w


def calibra():
    """Ajusta os multiplicadores para os totais nacionais baterem com as fontes."""
    pop_reg = {}
    for p, reg, _ in UFS.values():
        pop_reg[reg] = pop_reg.get(reg, 0) + p
    tot = sum(pop_reg.values())
    classe = [sum(pop_reg[g] * CLASSE_REGIAO[g][i] for g in pop_reg) / tot for i in range(5)]
    celulas = [(a, s, c, q[s == "F"] * classe[i]) for (a, _), q in IDADES.items() if a >= 25
               for s in "MF" for i, c in enumerate(CLASSES)]
    m = [x / 100 for x in ALVO_ESCOLA]
    for _ in range(60):
        soma = [0.0] * 4
        for a, s, c, w in celulas:
            p = pesos_escola(m, a, s, c)
            t = sum(p)
            for i in range(4):
                soma[i] += w * p[i] / t
        t = sum(soma)
        m = [m[i] * (ALVO_ESCOLA[i] / 100) / (soma[i] / t) for i in range(4)]
    k = ALVO_IPHONE * sum(classe) / sum(classe[i] * AF_IPHONE[c] for i, c in enumerate(CLASSES))
    return m, k


def usa_internet(idade):  # PNAD TIC 2025; 14-59 derivado do total de 90,5%
    return .844 if idade < 14 else .95 if idade < 60 else .745


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", ".", t).strip(".") or "pessoa"


def nascimento(r, idade, ref):
    def recua(anos):
        try:
            return ref.replace(year=ref.year - anos)
        except ValueError:
            return ref.replace(year=ref.year - anos, day=28)
    ini, fim = recua(idade + 1) + timedelta(days=1), recua(idade)
    return ini + timedelta(days=r.randrange((fim - ini).days + 1))


def cpf_invalido(r):
    """CPF com dígito verificador errado de propósito: nunca pertence a alguém."""
    n = [r.randrange(10) for _ in range(9)]
    for _ in range(2):
        d = sum(x * y for x, y in zip(n, range(len(n) + 1, 1, -1))) * 10 % 11 % 10
        n.append(d)
    n[10] = (n[10] + r.randrange(1, 10)) % 10
    s = "".join(map(str, n))
    return f"{s[:3]}.{s[3:6]}.{s[6:9]}-{s[9:]}"


class Gerador:
    def __init__(self, a):
        self.a, self.r = a, random.Random(a.semente)
        self.ref = a.data_ref
        self.m, self.k = calibra()
        self.extras = [le_extra(x) for x in a.extra]
        self.usados = set()

    def bate(self, p, f):
        return ((not f["classe"] or p["classe"] in f["classe"]) and
                (not f["escolaridade"] or ESCOLAS.index(p["escolaridade"]) in f["escolaridade"]))

    def filtros(self):
        a = self.a
        return {"idade": a.idade, "sexo": a.sexo, "uf": a.uf, "classe": a.classe, "escolaridade": a.escolaridade}

    def pessoa(self, i, f=None, prefixo="P"):
        r, f = self.r, f or self.filtros()
        lo, hi = f["idade"]
        cel = []
        for (a, b), q in IDADES.items():
            for idade in range(max(a, lo), min(b, hi) + 1):
                forma = (b + 1 - idade) if a == 70 else 1  # 70+: menos gente a cada ano
                norma = sum(range(1, b - a + 2)) if a == 70 else b - a + 1
                for s in "MF":
                    if not f["sexo"] or s == f["sexo"]:
                        cel.append(((idade, s), q[s == "F"] * forma / norma))
        ufs = [u for u in UFS if not f["uf"] or u in f["uf"]]
        for _ in range(20000):
            idade, sexo = sorteia(r, [c[0] for c in cel], [c[1] for c in cel])
            online = r.random() < usa_internet(idade)
            if not online and not self.a.incluir_offline:
                continue
            uf = sorteia(r, ufs, [UFS[u][0] for u in ufs])
            classe = sorteia(r, CLASSES, CLASSE_REGIAO[UFS[uf][1]])
            if idade < 15:
                esc = ESCOLAS[0]
            elif idade < 18:
                esc = sorteia(r, ESCOLAS[:2], [.35, .65])
            else:
                esc = sorteia(r, ESCOLAS, pesos_escola(self.m, idade, sexo, classe))
            p = {"classe": classe, "escolaridade": esc}
            if self.bate(p, f):
                break
        else:
            sys.exit("Filtros restritivos demais: quase ninguém combina. Afrouxe idade, classe ou escolaridade.")
        cidade, ddd = r.choice(UFS[uf][2].split("|")).rsplit(" ", 1)
        nasc = nascimento(r, idade, self.ref)
        nomes = next(v for lim, v in NOMES.items() if nasc.year <= lim)[sexo == "F"].split()
        for _ in range(50):
            sob = r.sample(SOBRENOMES, r.choice([1, 2, 2]))
            nome = " ".join([r.choice(nomes)] + sob)
            if nome not in self.usados:
                break
        self.usados.add(nome)
        pid = f"{prefixo}{i:03d}"
        out = {"id": pid, "nome": nome, "sexo": sexo, "nascimento": nasc.isoformat(), "idade": idade,
               "cidade": cidade, "uf": uf, "email": f"{slug(nome)}.{pid.lower()}@example.com",
               "telefone": f"({ddd}) 90000-{r.randrange(10000):04d}", "escolaridade": esc, "classe": classe,
               "aparelho": "iPhone" if r.random() < min(.95, self.k * AF_IPHONE[classe]) else "Android"}
        if self.a.incluir_offline:
            out["usa_internet"] = "sim" if online else "não"
        if self.a.cpf:
            out["cpf"] = cpf_invalido(r)
        for nome_c, fn in self.extras:
            out[nome_c] = fn(r)
        return out


def le_extra(spec):
    """campo=a:60,b:40 | campo=int:0:100 | campo=data:2026-01-01:2026-12-31"""
    try:
        campo, regra = spec.split("=", 1)
        if regra.startswith("int:"):
            lo, hi = map(int, regra[4:].split(":"))
            if lo > hi:
                raise ValueError
            return campo, lambda r: r.randint(lo, hi)
        if regra.startswith("data:"):
            lo, hi = map(date.fromisoformat, regra[5:].split(":"))
            if lo > hi:
                raise ValueError
            return campo, lambda r: (lo + timedelta(days=r.randrange((hi - lo).days + 1))).isoformat()
        pares = [(x.rsplit(":", 1) + ["1"])[:2] for x in regra.split(",")]
        ops, ps = [p[0].strip() for p in pares], [float(p[1]) for p in pares]
        return campo, lambda r: sorteia(r, ops, ps)
    except ValueError:
        sys.exit(f"--extra inválido: {spec!r}. Use campo=a:60,b:40 | campo=int:0:100 | campo=data:INI:FIM")


def extremos(g):
    """Casos que quebram telas e formulários. A coluna 'caso' diz o que cada um testa."""
    ref = g.ref
    bissexto = max(y for y in range(ref.year - 40, ref.year - 20) if y % 4 == 0)
    casos = [
        ("nome de uma palavra só", {"nome": "Dadá"}),
        ("nome muito longo", {"nome": "Maria Aparecida da Conceição Albuquerque de Vasconcelos Cavalcante dos Santos Figueiredo Neta"}),
        ("apóstrofo e hífen", {"nome": "Joana D'Ávila Sant'Anna-Müller"}),
        ("acentos e cedilha", {"nome": "Íris Conceição Gonçalves Araújo"}),
        ("alfabeto não latino", {"nome": "李娜 Oliveira"}),
        ("emoji no nome", {"nome": "Bia 🌻 Souza"}),
        ("espaços sobrando", {"nome": "  Pedro   Henrique  "}),
        ("texto que parece código", {"nome": "<b>Teste</b> & \"Cia\""}),
        ("texto que parece fórmula", {"nome": "=1+1"}),
        ("e-mail com + e maiúsculas", {"email": "Nome.Sobrenome+Teste@Example.com"}),
        ("e-mail muito longo", {"email": "a" * 60 + "@example.com"}),
        ("campos opcionais vazios", {"telefone": "", "cidade": "", "uf": ""}),
        ("nascido em 29 de fevereiro", {"nascimento": f"{bissexto}-02-29"}),
        ("faz 18 anos hoje", {"nascimento": _anos(ref, 18, antes=True)}),
        ("faz 18 anos amanhã", {"nascimento": _anos(ref + timedelta(days=1), 18)}),
        ("mais de 100 anos", {"nascimento": _anos(ref, 101, antes=True)}),
        ("homônimo 1 (mesmo nome, outra pessoa)", {"nome": "Ana Paula Silva"}),
        ("homônimo 2 (mesmo nome, outra pessoa)", {"nome": "Ana Paula Silva"}),
    ]
    out = []
    for i, (caso, muda) in enumerate(casos, 1):
        p = g.pessoa(i, prefixo="X")
        p.update(muda)
        n = date.fromisoformat(p["nascimento"])
        p["idade"] = ref.year - n.year - ((ref.month, ref.day) < (n.month, n.day))
        if "nome" in muda:
            p["email"] = f"{slug(p['nome'])}.{p['id'].lower()}@example.com"
        p["caso"] = caso
        out.append(p)
    return out


def _anos(d, n, antes=False):
    try:
        return d.replace(year=d.year - n).isoformat()
    except ValueError:
        return date(d.year - n, 2, 28).isoformat() if antes else date(d.year - n, 3, 1).isoformat()


def escreve(ps, formato, tabela):
    cols = list(dict.fromkeys(k for p in ps for k in p))
    ps = [{c: p.get(c, "") for c in cols} for p in ps]
    if formato == "json":
        return json.dumps(ps, ensure_ascii=False, indent=1)
    if formato == "sql":
        def v(x):
            return "NULL" if x == "" else str(x) if isinstance(x, (int, float)) else "'" + str(x).replace("'", "''") + "'"
        linhas = ",\n".join("(" + ", ".join(v(p[c]) for c in cols) + ")" for p in ps)
        return f"INSERT INTO {tabela} ({', '.join(cols)}) VALUES\n{linhas};\n"
    b = io.StringIO()
    w = csv.DictWriter(b, cols, lineterminator="\n")
    w.writeheader()
    w.writerows(ps)
    return b.getvalue()


def cmd_dados(a, g):
    ps = [g.pessoa(i) for i in range(1, a.n + 1)]
    if a.vazios:
        for p in ps:
            for c in ("telefone", "cidade", *(n for n, _ in g.extras)):
                if g.r.random() * 100 < a.vazios:
                    p[c] = ""
    if a.extremos:
        for p in ps:
            p["caso"] = ""
        ps += extremos(g)
    destino = a.saida or f"pessoas.{a.formato}"
    # utf-8-sig no CSV: o Excel abre os acentos certos
    with open(destino, "w", encoding="utf-8-sig" if a.formato == "csv" else "utf-8", newline="") as fh:
        fh.write(escreve(ps, a.formato, a.tabela))
    comuns = ps[:a.n]
    ids = sorted(p["idade"] for p in comuns)
    fem = sum(p["sexo"] == "F" for p in comuns)
    sup = sum(p["escolaridade"] == ESCOLAS[3] for p in comuns)
    ip = sum(p["aparelho"] == "iPhone" for p in comuns)
    print(f"{destino}: {len(ps)} pessoas ({len(ps) - a.n} extremos) | semente {a.semente} | ref {a.data_ref}")
    print(f"idade {ids[0]}-{ids[-1]}, mediana {ids[len(ids) // 2]} | mulheres {fem}/{a.n} | superior {sup}/{a.n} | iPhone {ip}/{a.n}")
    print("colunas: " + ", ".join(dict.fromkeys(k for p in ps for k in p)))


def cmd_painel(a, g):
    n, r = a.n, g.r
    cota = {"fora do público": max(1, n // 8), "cético": max(1, n // 4), "borda": max(1, n // 6)} if n >= 4 else {}
    papeis = [k for k, q in cota.items() for _ in range(q)]
    papeis = ["central"] * (n - len(papeis)) + papeis[::-1]
    base = g.filtros()
    filas = {}
    for eixo, vals in EIXOS.items():  # percorre todos os valores antes de repetir
        fila = []
        while len(fila) < n:
            fila += r.sample(vals, len(vals))
        filas[eixo] = fila
    lo_t, hi_t = a.tema
    dentro_t = list(range(lo_t, hi_t + 1))
    niveis = {"central": dentro_t, "cético": dentro_t, "borda": list(range(max(0, lo_t - 1), min(4, hi_t + 1) + 1)),
              "fora do público": [x for x in range(5) if x not in dentro_t] or dentro_t}
    fila_t = {k: [] for k in niveis}
    # sorteio à parte: não muda as pessoas que uma semente já gerava
    rj = random.Random(f"jeito-{a.semente}")
    jeitos = []
    while len(jeitos) < n:
        jeitos += rj.sample(JEITOS, len(JEITOS))
    linhas, pessoas = [], []
    for i, papel in enumerate(papeis, 1):
        chave = "central" if papel == "cético" else papel
        fila_t[chave] = fila_t[chave] or r.sample(niveis[chave], len(niveis[chave]))
        nivel = fila_t[chave].pop()
        trava = filas["trava"][i - 1]
        if nivel >= 3 and trava.startswith("linguagem"):  # quem usa bem não trava em termo técnico
            trava = r.choice([x for x in EIXOS["trava"] if x != trava])
        f = dict(base)
        if papel == "borda":
            lo, hi = base["idade"]
            f.update(idade=(max(18 if lo >= 18 else 10, lo - 8), min(90, hi + 8)), classe=None, escolaridade=None)
        elif papel == "fora do público":
            lo = 18 if base["idade"][0] >= 18 else 10
            f = {"idade": (lo, 90), "sexo": None, "uf": None, "classe": None, "escolaridade": None}
        restrito = base != {"idade": (18, 90), "sexo": None, "uf": None, "classe": None, "escolaridade": None}
        for _ in range(500):
            p = g.pessoa(i, f)
            dentro = (base["idade"][0] <= p["idade"] <= base["idade"][1] and g.bate(p, base)
                      and (not base["uf"] or p["uf"] in base["uf"]) and (not base["sexo"] or p["sexo"] == base["sexo"]))
            if papel != "fora do público" or not restrito or not dentro:
                break
        aparelho = p["aparelho"]
        extra = "".join(f" | {c}: {p[c]}" for c, _ in g.extras)
        linhas.append(f"P{i} [{papel}] {p['nome']}, {p['idade']}, {p['cidade']}/{p['uf']} | {p['escolaridade']}, "
                      f"classe {p['classe']}, {aparelho} | tema: {TEMA[nivel]} | motivo: {filas['motivo'][i - 1]}"
                      f" | trava: {trava} | uso: {filas['uso'][i - 1]} | jeito: {jeitos[i - 1]}{extra}")
        pessoas.append({"id": f"P{i}", "papel": papel, "nome": p["nome"], "idade": p["idade"], "cidade": p["cidade"],
                        "uf": p["uf"], "escolaridade": p["escolaridade"], "classe": p["classe"], "aparelho": aparelho,
                        "tema": TEMA[nivel], "motivo": filas["motivo"][i - 1], "trava": trava,
                        "uso": filas["uso"][i - 1],
                        "jeito": jeitos[i - 1]})
        for c, _ in g.extras:  # campo do produto não pode apagar campo do painel
            pessoas[-1][f"produto_{c}" if c in pessoas[-1] else c] = p[c]
    if a.formato == "json":  # uma pessoa por linha: legível e barato
        corpo = ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in pessoas)
        txt = f'{{"semente":{a.semente},"ref":"{a.data_ref}","pessoas":[\n{corpo}\n]}}\n'
    else:
        txt = f"# Painel sintético (semente {a.semente}, ref {a.data_ref})\n" + "\n".join(linhas) + "\n"
    if a.saida:
        with open(a.saida, "w", encoding="utf-8") as fh:
            fh.write(txt)
    print(txt, end="")


def faixa(t):
    m = re.fullmatch(r"(\d+)-(\d+)", t)
    if not m or not 0 <= int(m[1]) <= int(m[2]) <= 90:
        raise argparse.ArgumentTypeError("use MIN-MAX entre 0 e 90, ex.: 25-45")
    return int(m[1]), int(m[2])


def nivel_tema(t):
    if not re.fullmatch(r"[0-4]-[0-4]", t) or t[0] > t[2]:
        raise argparse.ArgumentTypeError("use MIN-MAX entre 0 (nunca ouviu falar) e 4 (domina), ex.: 0-2")
    return int(t[0]), int(t[2])


def lista(validos):
    def f(t):
        v = [x.strip().upper() for x in t.split(",")]
        ruins = [x for x in v if x not in validos]
        if ruins:
            raise argparse.ArgumentTypeError(f"{', '.join(ruins)} não existe; opções: {', '.join(validos)}")
        return v
    return f


def main():
    c = argparse.ArgumentParser(add_help=False)
    c.add_argument("--idade", type=faixa, default=(18, 90), help="ex.: 25-45 (padrão 18-90)")
    c.add_argument("--sexo", choices=["M", "F"])
    c.add_argument("--uf", type=lista(UFS), help="ex.: SP,RJ")
    c.add_argument("--classe", type=lista(CLASSES), help="AB1,B2,C1,C2,DE")
    c.add_argument("--escolaridade", help="FI,FC,MC,SC (fundamental inc./comp., médio, superior)",
                   type=lambda t: [["FI", "FC", "MC", "SC"].index(x) for x in lista(["FI", "FC", "MC", "SC"])(t)])
    c.add_argument("--extra", action="append", default=[], help="campo=a:60,b:40 | campo=int:0:100 | campo=data:INI:FIM")
    c.add_argument("--semente", type=int, default=None, help="repete o mesmo resultado")
    c.add_argument("--data-ref", type=date.fromisoformat, default=date.today(), help="data usada para calcular idades")
    c.add_argument("--incluir-offline", action="store_true", help="inclui quem não usa internet")
    c.add_argument("--saida")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("dados", parents=[c], help="massa de teste em arquivo")
    d.add_argument("n", type=int)
    d.add_argument("--formato", choices=["json", "csv", "sql"], default="json")
    d.add_argument("--tabela", default="pessoas")
    d.add_argument("--extremos", action="store_true", help="acrescenta casos que quebram formulários")
    d.add_argument("--vazios", type=float, default=0, help="%% de campos opcionais em branco")
    d.add_argument("--cpf", action="store_true", help="CPF com dígito inválido de propósito")
    p = sp.add_parser("painel", parents=[c], help="perfis compactos para reagir a algo")
    p.add_argument("n", type=int, nargs="?", default=6)
    p.add_argument("--tema", type=nivel_tema, default=(0, 4), help="nível do público no tema, 0 a 4, ex.: 0-2")
    p.add_argument("--formato", choices=["json", "md"], default="json")
    p.set_defaults(cpf=False)
    a = ap.parse_args()
    if a.n < 1 or a.n > 100000:
        ap.error("n deve ficar entre 1 e 100000")
    if a.semente is None:
        a.semente = random.SystemRandom().randrange(10 ** 6)
    (cmd_dados if a.cmd == "dados" else cmd_painel)(a, Gerador(a))


if __name__ == "__main__":
    main()
