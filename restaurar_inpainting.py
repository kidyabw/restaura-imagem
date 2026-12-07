"""Executa o inpainting nas fotografias com máscaras preparadas no Photoshop.

Executar a partir da raiz do projeto:
    python restaurar_inpainting.py
"""

from pathlib import Path

from src.inpainting import aplicar_inpainting
from src.processamento import carregar_imagem, salvar_imagem


PARES = (
    (
        "mask1",
        Path("dataset/originais/mak.png"),
        Path("dataset/mascaras/mask1.png"),
    ),
    (
        "mask2",
        Path("dataset/originais/ishodnoe-izobrazhenie-1024x1005.jpg"),
        Path("dataset/mascaras/mask2.png"),
    ),
)

RAIO = 3.0
METODO = "telea"


for nome, caminho_imagem, caminho_mascara in PARES:
    imagem = carregar_imagem(caminho_imagem)
    mascara = carregar_imagem(caminho_mascara, grayscale=True)

    imagem_restaurada = aplicar_inpainting(
        imagem,
        mascara,
        raio=RAIO,
        metodo=METODO,
    )

    caminho_saida = Path("results/imagens") / f"inpainting_{nome}.png"
    salvar_imagem(imagem_restaurada, caminho_saida)
    print(f"Imagem restaurada guardada em: {caminho_saida}")
