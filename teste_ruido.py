
from src.processamento import carregar_imagem, salvar_imagem
from src.ruido import adicionar_ruido_sal_pimenta


imagem = carregar_imagem(
    "dataset/originais/ishodnoe-izobrazhenie-1024x1005.jpg"
)

intensidades = [0.02, 0.05, 0.10]

for intensidade in intensidades:

    imagem_ruidosa, mascara = adicionar_ruido_sal_pimenta(
        imagem,
        intensidade=intensidade,
        seed=42,
        return_mask=True,
    )

    caminho = (
        f"dataset/ruido/ruido_"
        f"{int(intensidade * 100)}.png"
    )

    salvar_imagem(imagem_ruidosa, caminho)
    caminho_mascara = (
        f"dataset/mascaras/mascara_"
        f"{int(intensidade * 100)}.png"
    )
    salvar_imagem(mascara, caminho_mascara)

    print(
        f"Ruído de {intensidade * 100:.0f}% "
        "e respetiva máscara gerados com sucesso."
    )
