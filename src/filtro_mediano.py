
import cv2
import numpy as np
from numpy.typing import NDArray


def aplicar_filtro_mediano(
    imagem: NDArray[np.uint8],
    tamanho_janela: int = 3
) -> NDArray[np.uint8]:
    """
    Aplica o filtro mediano para remover ruído
    Salt and Pepper.
    """

    if tamanho_janela <= 1 or tamanho_janela % 2 == 0:
        raise ValueError(
            "O tamanho da janela deve ser ímpar e maior que 1."
        )

    if imagem.dtype != np.uint8:
        raise TypeError(
            "A imagem deve ser do tipo uint8."
        )

    imagem_filtrada = cv2.medianBlur(
        imagem,
        tamanho_janela
    )

    return imagem_filtrada
