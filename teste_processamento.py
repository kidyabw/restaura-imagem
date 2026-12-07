
from pathlib import Path

from src.processamento import (
    carregar_imagem, # type: ignore
    get_imagem_info, # pyright: ignore[reportUnknownVariableType, reportUnknownVariableType, reportUnknownVariableType, reportUnknownVariableType] # type: ignore # type: ignore # type: ignore # type: ignore # type: ignore # type: ignore # type: ignore # type: ignore # type: ignore # type: ignore # type: ignore
    salvar_imagem, # pyright: ignore[reportUnknownVariableType]
)


# Caminho da fotografia original
image_path = Path("dataset/originais/ishodnoe-izobrazhenie-1024x1005.jpg")

# Carregar imagem
image = carregar_imagem(image_path) # type: ignore

# Obter informações
info = get_imagem_info(image) # type: ignore

print("INFORMAÇÕES DA IMAGEM")
print("----------------------")

for key, value in info.items(): # type: ignore
    print(f"{key}: {value}")

# Guardar uma cópia
salvar_imagem(
    image, # type: ignore
    "results/imagens/fotografia_copia.jpg"
)

print("\nImagem carregada e guardada com sucesso!")
