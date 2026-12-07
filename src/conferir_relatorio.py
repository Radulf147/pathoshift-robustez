# Confere os numeros do relatorio (relatorio/relatorio.tex): cada numero do texto tem que
# aparecer em algum arquivo de resultados/ ou em notas/decisoes.md.
# Uso: .venv\Scripts\python.exe src\conferir_relatorio.py [--todos] [--contexto]
#   sem opcao, mostra so os numeros que nao bateram
#   --todos mostra tambem onde cada numero foi achado
#   --contexto confere tambem o contexto dos decimais (abaixo)
# Regras da comparacao:
#   - 0,9837 bate com 0,9837 ou com um valor com mais casas que arredonda para ele (0.98366 do
#     json). Inteiros so batem com o mesmo inteiro, sem arredondar.
#   - o sinal conta: -0,31 nao bate com +0,31
#   - numero grudado em letra (B-M3, D10, H1, F1, EfficientNet-B0, ResNet-50, 210H) e nome, e
#     nao entra
#   - potencia de 10 (1e-4) e codigo de commit sao comparados como texto
# O que nao bate nas fontes principais e procurado nas outras notas, no codigo, no enunciado e
# nas saidas dos notebooks, so para dizer de onde o numero veio.
# Contexto (--contexto):
#   - Tabelas II e III: cada celula e comparada com a mesma coluna da mesma linha (modelo, ou
#     comparacao e validacao) em robustez_oficial.md, comparacao_*.md e bootstrap_*.md
#   - Tabela IV: o F1 de cada classe e o F1-macro sao comparados com os json dos entregaveis
#     (resultados/final/metricas_validation.json e metricas_robustness.json), com 4 casas
#   - texto corrido: cada decimal tem que aparecer numa linha da fonte que cite os mesmos
#     modelos da frase (o modelo e a seed tambem saem da pasta do arquivo, como
#     resultados/B-M3/seed42/). Quando a linha da fonte tem so parte dos modelos, ou a frase nao
#     cita modelo, o numero vai para a lista de conferencia a mao.

import csv
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TEX = RAIZ / "relatorio" / "relatorio.tex"
CASAS = range(7)

# numero com sinal opcional, fora de nomes: 2.250, 0,9845, 0.15, 13, -0,31
NUMERO = re.compile(r"(?<![\w.,])(?<![A-Za-z]-)([+\-]?)(\d+(?:[.,]\d+)*)(?![\w]|[.,]\d)")
# potencia de 10 escrita como 1e-4, e codigo de commit (7 ou mais digitos hexadecimais)
POTENCIA = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?e[-+]?\d+\b")
COMMIT = re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b")
MILHAR = re.compile(r"\d{1,3}(\.\d{3})+")
MODELO = re.compile(r"(?<![\w-])([AB]-M[1-5](?:ab|a|b)?)(?!\w)")
# frase: termina em ponto seguido de espaco e letra maiuscula
FIM_DE_FRASE = re.compile(r"(?<=[.?!])\s+(?=[A-ZÀ-Ú])")


def valor(texto, ingles):
    # Decimal do numero, ou None se nao for numero (versao como 2.15.0)
    # ingles: csv e json, com ponto decimal. Nos .md, a virgula e decimal e o ponto separa milhar
    if ingles:
        if "," in texto or texto.count(".") > 1:
            return None
        return Decimal(texto)
    if "," in texto:
        inteiro, _, decimal = texto.rpartition(",")
        if "," in inteiro or ("." in inteiro and not MILHAR.fullmatch(inteiro)):
            return None
        return Decimal(inteiro.replace(".", "") + "." + decimal)
    if MILHAR.fullmatch(texto) and not texto.startswith("0."):
        return Decimal(texto.replace(".", ""))
    if texto.count(".") > 1:
        return None
    return Decimal(texto)


def numeros(linha, ingles=False):
    # lista de (texto original, valor com sinal, casas decimais)
    achados = []
    for m in NUMERO.finditer(linha):
        sinal, texto = m.group(1), m.group(2)
        v = valor(texto, ingles)
        if v is None:
            continue
        if sinal == "-":
            v = -v
        casas = max(0, -v.as_tuple().exponent)
        achados.append((sinal + texto, v, casas))
    return achados


def chaves(v, casas):
    # formas do numero que um texto pode citar: ele mesmo com mais zeros e, se tem casas
    # decimais, arredondado para menos casas (mas nunca para inteiro)
    for d in CASAS:
        try:
            q = v.quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
        except InvalidOperation:
            continue
        if d == 0 and q != v:
            continue
        yield d, str(q), d >= casas


def texto_do_notebook(arquivo):
    # so as saidas das celulas, como o leitor ve
    partes = []
    for celula in json.loads(arquivo.read_text(encoding="utf-8"))["cells"]:
        for saida in celula.get("outputs", []):
            if "text" in saida:
                partes.append("".join(saida["text"]))
            elif "text/plain" in saida.get("data", {}):
                partes.append("".join(saida["data"]["text/plain"]))
    return "\n".join(partes)


def linhas_do_json(dado, caminho=""):
    # cada valor do json vira uma linha "chave.subchave: valor", que guarda a classe e a
    # metrica como contexto. Indice de lista vira i0, i1, para nao contar como numero
    if isinstance(dado, dict):
        for chave, item in dado.items():
            yield from linhas_do_json(item, f"{caminho}.{chave}" if caminho else str(chave))
    elif isinstance(dado, list):
        for i, item in enumerate(dado):
            yield from linhas_do_json(item, f"{caminho}.i{i}")
    else:
        yield f"{caminho}: {dado}"


def linhas_do_arquivo(arquivo):
    # (linhas, ingles). No csv, os campos ficam separados por " | ", porque o numero logo depois
    # da virgula do csv nao seria lido
    if arquivo.suffix == ".ipynb":
        return texto_do_notebook(arquivo).splitlines(), False
    if arquivo.suffix == ".json":
        return list(linhas_do_json(json.loads(arquivo.read_text(encoding="utf-8")))), True
    if arquivo.suffix == ".csv":
        with open(arquivo, encoding="utf-8", newline="") as f:
            return [" | ".join(campos) for campos in csv.reader(f)], True
    texto = arquivo.read_text(encoding="utf-8", errors="replace").replace("\u2212", "-")
    return texto.splitlines(), False


def fontes_principais():
    arquivos = []
    for arquivo in sorted((RAIZ / "resultados").rglob("*")):
        if not arquivo.is_file() or arquivo.suffix not in (".md", ".txt", ".json", ".csv"):
            continue
        # as predicoes tem uma confianca por imagem e bateriam com quase qualquer numero
        if arquivo.name.startswith("predictions"):
            continue
        # testes de ambiente, fora do git
        if any(parte.startswith("teste_") for parte in arquivo.relative_to(RAIZ).parts):
            continue
        arquivos.append(arquivo)
    arquivos.append(RAIZ / "notas" / "decisoes.md")
    # os textos (.md e .txt) primeiro, para o relatorio apontar para eles quando o numero
    # tambem esta numa tabela de csv ou json
    return sorted(arquivos, key=lambda a: a.suffix in (".csv", ".json"))


def fontes_secundarias():
    arquivos = [RAIZ / "notas" / "arquitetura.md", RAIZ / "notas" / "planejamento.md",
                RAIZ / "docs" / "especificacao_trabalho.txt"]
    arquivos += sorted(RAIZ.joinpath("notebooks").glob("*.ipynb"))
    arquivos += [a for a in sorted(RAIZ.joinpath("src").glob("*.py")) if a.name != Path(__file__).name]
    return [a for a in arquivos if a.exists()]


def modelos_do_caminho(nome):
    # resultados/B-M3/seed42/... e B-M3; resultados/final/ tem os entregaveis do B-M3 (D15)
    if nome.startswith("resultados/final/"):
        return {"B-M3"}
    return set(MODELO.findall(nome))


def indexar(arquivos):
    # indice: para cada chave (casas, valor), {"exato": [...], "arredondado": [...]}, com ate 3 arquivos
    # em cada lista. ocorrencias: so dos decimais exatos, para cada chave, a lista de
    # (arquivo, numero da linha, modelos da linha e da pasta, linha). Devolve tambem o texto
    # todo, para os codigos
    indice = {}
    ocorrencias = {}
    textos = []
    for arquivo in arquivos:
        linhas, ingles = linhas_do_arquivo(arquivo)
        textos.append("\n".join(linhas).lower())
        nome = arquivo.relative_to(RAIZ).as_posix()
        da_pasta = modelos_do_caminho(nome)
        for n, linha in enumerate(linhas, start=1):
            for _, v, casas in numeros(linha, ingles):
                for d, q, exato in chaves(v, casas):
                    lista = indice.setdefault((d, q), {"exato": [], "arredondado": []})
                    lista = lista["exato" if exato else "arredondado"]
                    if nome not in lista and len(lista) < 3:
                        lista.append(nome)
                    if exato and d > 0:
                        lista = ocorrencias.setdefault((d, q), [])
                        if len(lista) < 200:
                            lista.append((nome, n, da_pasta | set(MODELO.findall(linha)), linha.strip()))
    return indice, ocorrencias, "\n".join(textos)


def limpar_linha(linha):
    # tira comentario e comandos do LaTeX que nao sao texto, e deixa os numeros como no texto
    linha = re.sub(r"(?<!\\)%.*", "", linha)
    linha = linha.replace("$-$", "-").replace("{,}", ",").replace("\\%", "%").replace("~", " ")
    linha = re.sub(r"(\d+)\\cdot\s*10\^\{(-?\d+)\}", r"\1e\2", linha)
    linha = re.sub(r"10\^\{(-?\d+)\}", r"1e\1", linha)
    linha = re.sub(r"\\(ref|label|bibliography|bibliographystyle|graphicspath)\{[^}]*\}", " ", linha)
    linha = re.sub(r"\\includegraphics(\[[^\]]*\])?\{[^}]*\}", " ", linha)
    linha = re.sub(r"\\(renewcommand|setlength)\{[^}]*\}\{[^}]*\}", " ", linha)
    linha = re.sub(r"\\begin\{tabular\}\{[^}]*\}", " ", linha)
    # no \cite fica so o texto opcional, com as paginas dos slides
    linha = re.sub(r"\\cite(\[([^\]]*)\])?\{[^}]*\}", lambda m: " " + (m.group(2) or "") + " ", linha)
    linha = re.sub(r"\\[A-Za-z]+\*?", " ", linha)
    linha = re.sub(r"\\[,;:! ]", " ", linha)
    return linha


def tabela_md(arquivo):
    # linhas de todas as tabelas markdown do arquivo, como dicionarios de cabecalho para celula
    linhas = []
    cabecalho = None
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        if not linha.startswith("|"):
            cabecalho = None
            continue
        celulas = [c.strip() for c in linha.strip().strip("|").split("|")]
        if cabecalho is None:
            cabecalho = celulas
        elif not set(linha) <= set("|- "):
            linhas.append(dict(zip(cabecalho, celulas)))
    return linhas


def celulas_do_tex(linha):
    # celulas de uma linha de tabela do .tex, ja sem comandos e sem o \\ do fim
    return [c.replace("\\", "").strip() for c in limpar_linha(linha).split("&")]


def quatro_casas(x):
    # 0.98608 vira "0,9861", como no relatorio
    return f"{x:.4f}".replace(".", ",")


def conferir_tabelas(linhas_tex):
    # Tabela I (6 colunas) contra robustez_oficial.md e comparacao_*.md, Tabela II (5 colunas,
    # L ou E na segunda) contra bootstrap_*.md e Tabela III (3 colunas, classe na primeira)
    # contra os json dos entregaveis. Devolve (celulas conferidas, diferencas)
    pasta = RAIZ / "resultados"
    entregaveis = [json.loads((pasta / "final" / f"metricas_{m}.json").read_text(encoding="utf-8"))
                   for m in ("validation", "robustness")]
    por_classe = {}
    for metricas in entregaveis:
        for classe, medidas in metricas["by_class"].items():
            por_classe.setdefault(classe, []).append(quatro_casas(medidas["f1"]))
        por_classe.setdefault("F1-macro", []).append(quatro_casas(metricas["f1_macro"]))
    robustez = {l["Modelo"]: l for l in tabela_md(pasta / "robustez_oficial.md")}
    estressado = {}
    for arquivo in sorted(pasta.glob("comparacao_*.md")):
        for l in tabela_md(arquivo):
            estressado[l["Modelo"]] = l["F1 estressado médio"]
    bootstrap = {}
    for arquivo in sorted(pasta.glob("bootstrap_*.md")):
        for l in tabela_md(arquivo):
            if "Comparação" in l:
                bootstrap[(l["Comparação"], l["Validação"])] = l
    validacao = {"L": "limpa", "E": "estressada"}

    conferidas, diferencas = 0, []
    dentro = False
    for n, linha in enumerate(linhas_tex, start=1):
        if "\\begin{tabular}" in linha:
            dentro = True
        if "\\end{tabular}" in linha:
            dentro = False
        if not dentro or "&" not in linha:
            continue
        c = celulas_do_tex(linha)
        if len(c) == 6 and c[0] in robustez:
            fonte = robustez[c[0]]
            esperado = [fonte["F1 limpo"], estressado.get(c[0], "?"),
                        fonte["Queda média na validação estressada"], fonte["F1 na robustez"],
                        fonte["Queda na robustez"]]
        elif len(c) == 5 and c[1] in validacao:
            fonte = bootstrap.get((c[0], validacao[c[1]]))
            if fonte is None:
                diferencas.append((n, c[0], "comparação que não está nos bootstrap_*.md"))
                continue
            esperado = [fonte["Diferença (seed 42)"], fonte["Intervalo de 95%"], fonte["Consistente"]]
        elif len(c) == 3 and c[0] in por_classe:
            esperado = por_classe[c[0]]
        else:
            continue
        for tex, fonte in zip(c[-len(esperado):], esperado):
            conferidas += 1
            if tex.replace(" ", "") != fonte.replace(" ", ""):
                diferencas.append((n, c[0], f"no .tex {tex}, na fonte {fonte}"))
    return conferidas, diferencas


def unidades_do_texto(linhas_tex, inicio):
    # frases do texto corrido, fora das tabelas: (linha do .tex, frase limpa)
    unidades = []
    dentro = False
    for n, linha in enumerate(linhas_tex[inicio:], start=inicio + 1):
        if "\\begin{tabular}" in linha:
            dentro = True
        if "\\end{tabular}" in linha:
            dentro = False
            continue
        if dentro:
            continue
        limpa = COMMIT.sub(" ", POTENCIA.sub(" ", limpar_linha(linha)))
        for frase in FIM_DE_FRASE.split(limpa):
            unidades.append((n, frase))
    return unidades


def conferir_contexto(linhas_tex, inicio, ocorrencias):
    # cada decimal do texto corrido contra as linhas das fontes que tem o mesmo valor
    resultado = []
    for n, frase in unidades_do_texto(linhas_tex, inicio):
        da_frase = set(MODELO.findall(frase))
        for texto, v, casas in numeros(frase):
            if casas == 0:
                continue
            achadas = ocorrencias.get((casas, str(v)), [])
            if not da_frase:
                situacao = "sem modelo na frase"
            elif any(da_frase <= o[2] for o in achadas):
                situacao = "ok"
            elif any(da_frase & o[2] for o in achadas):
                situacao = "parcial"
            else:
                situacao = "fora de contexto"
            # mostra primeiro as linhas da fonte com mais modelos em comum
            achadas = sorted(achadas, key=lambda o: -len(da_frase & o[2]))
            resultado.append((n, texto, sorted(da_frase), situacao, achadas, frase.strip()))
    return resultado


def main():
    todos = "--todos" in sys.argv
    contexto = "--contexto" in sys.argv
    linhas = TEX.read_text(encoding="utf-8").splitlines()
    inicio = next(i for i, l in enumerate(linhas) if "\\begin{document}" in l)

    principal, ocorrencias, texto_principal = indexar(fontes_principais())
    secundario, _, texto_secundario = indexar(fontes_secundarias())

    conferidos = []
    for n, linha in enumerate(linhas[inicio:], start=inicio + 1):
        limpa = limpar_linha(linha)
        # codigos comparados como texto
        for m in list(POTENCIA.finditer(limpa)) + list(COMMIT.finditer(limpa)):
            codigo = m.group(0).replace(",", ".").lower()
            if codigo in texto_principal:
                onde, tipo = "resultados/ ou notas/decisoes.md", "exato"
            elif codigo in texto_secundario:
                onde, tipo = "so em outra fonte", "texto"
            else:
                onde, tipo = "nenhum arquivo", "falta"
            conferidos.append((n, m.group(0), onde, tipo))
        limpa = COMMIT.sub(" ", POTENCIA.sub(" ", limpa))
        for texto, v, casas in numeros(limpa):
            chave = (casas, str(v))
            if chave in principal:
                achou = principal[chave]
                tipo = "exato" if achou["exato"] else "arredondado"
                conferidos.append((n, texto, ", ".join(achou[tipo]), tipo))
            elif chave in secundario:
                achou = secundario[chave]
                arquivos = achou["exato"] or achou["arredondado"]
                conferidos.append((n, texto, ", ".join(arquivos), "so em outra fonte"))
            else:
                conferidos.append((n, texto, "nenhum arquivo", "falta"))

    ok = [c for c in conferidos if c[3] in ("exato", "arredondado")]
    fora = [c for c in conferidos if c[3] not in ("exato", "arredondado")]
    print(f"== Conferencia dos numeros de {TEX.relative_to(RAIZ).as_posix()}")
    print(f"numeros conferidos: {len(conferidos)}")
    print(f"batem em resultados/ ou notas/decisoes.md: {len(ok)} "
          f"({sum(c[3] == 'exato' for c in ok)} exatos e "
          f"{sum(c[3] == 'arredondado' for c in ok)} por arredondamento)")
    # inteiros pequenos (paginas, contagens) aparecem em muitos arquivos, entao bater e uma
    # prova fraca. Decimais e numeros grandes sao a parte forte da conferencia
    pequenos = sum(re.fullmatch(r"\+?\d{1,2}", c[1]) is not None for c in ok)
    print(f"  dos que batem, {pequenos} sao inteiros menores que 100, que podem bater por "
          f"coincidencia")
    print(f"nao batem: {len(fora)}, dos quais {sum(c[3] == 'falta' for c in fora)} nao aparecem "
          f"em nenhum arquivo")
    if fora:
        print("\nNao batem (linha do .tex, numero, onde aparece):")
        for n, texto, onde, tipo in fora:
            print(f"  {n:4d}  {texto:>10}  {onde}")
    if todos:
        print("\nTodos (linha do .tex, numero, tipo, ate 3 arquivos onde aparece):")
        for n, texto, onde, tipo in conferidos:
            print(f"  {n:4d}  {texto:>10}  {tipo:<17}  {onde}")
    if not contexto:
        return

    print("\n== Contexto")
    conferidas, diferencas = conferir_tabelas(linhas)
    print(f"tabelas: {conferidas} celulas comparadas com a mesma linha e coluna da fonte, "
          f"{len(diferencas)} diferentes")
    for n, linha_tabela, motivo in diferencas:
        print(f"  {n:4d}  {linha_tabela}: {motivo}")

    resultado = conferir_contexto(linhas, inicio, ocorrencias)
    for situacao in ("ok", "parcial", "sem modelo na frase", "fora de contexto"):
        print(f"texto corrido, {situacao}: {sum(r[3] == situacao for r in resultado)} decimais")
    for n, texto, da_frase, situacao, achadas, frase in resultado:
        if situacao == "ok" and not todos:
            continue
        modelos = ", ".join(da_frase) or "nenhum"
        print(f"\n  {n:4d}  {texto}  [{situacao}; modelos da frase: {modelos}]")
        print(f"        frase: {frase[:160]}")
        for nome, k, tags, linha_fonte in achadas[:3]:
            print(f"        {nome}:{k} [{', '.join(sorted(tags))}] {linha_fonte[:110]}")


if __name__ == "__main__":
    main()
