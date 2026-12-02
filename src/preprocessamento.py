# Preparacao de toda imagem, nas duas familias (notas/arquitetura.md, secao 3).
# Primeiro o defeito, depois o pre-processamento do modelo. Nada disso e salvo em disco.

from perturbacoes import aplicar


def preparar_imagem(imagem, defeito=None, preproc=None):
    # defeito e (tipo, parametros, seed) ou None. Recebe e devolve RGB uint8
    if defeito is not None:
        imagem = aplicar(imagem, *defeito)
    # as tecnicas do M2 entram aqui quando forem escolhidas
    if preproc is not None:
        raise ValueError(f"pre-processamento {preproc} ainda nao implementado")
    return imagem
