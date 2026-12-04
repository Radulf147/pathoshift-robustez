# Confere os numeros do relatorio (relatorio/relatorio.tex): cada numero do texto tem que
# aparecer em algum arquivo de resultados/ ou em notas/decisoes.md.
# Uso: .venv\Scripts\python.exe src\conferir_relatorio.py [--todos]
#   sem --todos, mostra so os numeros que nao bateram; com --todos, mostra tambem onde cada
#   numero foi achado.
# Regras da comparacao:
#   - 0,9837 bate com 0,9837 ou com um valor com mais casas que arredonda para ele (0.98366 do
#     json). Inteiros so batem com o mesmo inteiro, sem arredondar.
#   - o sinal conta: -0,31 nao bate com +0,31
#   - numero grudado em letra (B-M3, D10, H1, F1, EfficientNet-B0, ResNet-50, 210H) e nome, e
#     nao entra
#   - potencia de 10 (1e-4) e codigo de commit sao comparados como texto
# O que nao bate nas fontes principais e procurado nas outras notas, no codigo, no enunciado e
# nas saidas dos notebooks, so para dizer de onde o numero veio.
# Limite: o script confere se o numero existe nas fontes, e nao se ele esta no contexto certo.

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


def indexar(arquivos):
    # chave (casas, valor) -> {"exato": [...], "arredondado": [...]}, com ate 3 arquivos em
    # cada lista, para conferir o contexto a mao. Devolve tambem o texto todo, para os codigos
    indice = {}
    textos = []
    for arquivo in arquivos:
        if arquivo.suffix == ".ipynb":
            texto = texto_do_notebook(arquivo)
        else:
            texto = arquivo.read_text(encoding="utf-8", errors="replace")
        texto = texto.replace("\u2212", "-")
        textos.append(texto.lower())
        ingles = arquivo.suffix in (".csv", ".json")
        nome = arquivo.relative_to(RAIZ).as_posix()
        for linha in texto.splitlines():
            for _, v, casas in numeros(linha, ingles):
                for d, q, exato in chaves(v, casas):
                    lista = indice.setdefault((d, q), {"exato": [], "arredondado": []})
                    lista = lista["exato" if exato else "arredondado"]
                    if nome not in lista and len(lista) < 3:
                        lista.append(nome)
    return indice, "\n".join(textos)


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


def main():
    todos = "--todos" in sys.argv
    linhas = TEX.read_text(encoding="utf-8").splitlines()
    inicio = next(i for i, l in enumerate(linhas) if "\\begin{document}" in l)

    principal, texto_principal = indexar(fontes_principais())
    secundario, texto_secundario = indexar(fontes_secundarias())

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


if __name__ == "__main__":
    main()
