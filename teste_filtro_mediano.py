
from src.processamento import carregar_imagem, salvar_imagem
from src.filtro_mediano import aplicar_filtro_mediano


intensidades = [2, 5, 10]
janelas = [3, 5, 7]

for intensidade in intensidades:

    caminho_imagem = (
        f"dataset/ruido/ruido_{2}.png"
    )

    imagem = carregar_imagem(caminho_imagem)

    for janela in janelas:

        imagem_filtrada = aplicar_filtro_mediano(
            imagem,
            tamanho_janela=janela
        )

        caminho_saida = (
            f"results/imagens/"
            f"restaurada_{intensidade}_"
            f"janela_{janela}.png"
        )

        salvar_imagem(
            imagem_filtrada,
            caminho_saida
        )

        print(
            f"Ruído {intensidade}% | "
            f"Janela {janela}x{janela}: "
            "restauração concluída."
        )
