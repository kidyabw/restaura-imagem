"""Preenchimento de áreas danificadas em imagens (inpainting)."""

from typing import Literal

import cv2
import numpy as np
from numpy.typing import NDArray


ImageArray = NDArray[np.uint8]
MaskArray = NDArray[np.uint8] | NDArray[np.bool_]
InpaintingMethod = Literal["telea", "navier_stokes"]


def aplicar_inpainting(
    imagem: ImageArray,
    mascara: MaskArray,
    raio: float = 3.0,
    metodo: InpaintingMethod = "telea",
) -> ImageArray:
    """Preenche os pixels indicados pela máscara.

    A imagem deve ser uint8, em escala de cinzentos (H x W) ou em BGR
    (H x W x 3). Na máscara, os valores diferentes de zero indicam os
    pixels a reconstruir; também é aceite uma máscara booleana. Em máscaras
    uint8, só valores a partir de 128 são considerados área danificada, para
    que as bordas suavizadas do pincel não alarguem demasiado a seleção.

    ``metodo`` escolhe entre Telea (``"telea"``) e Navier–Stokes
    (``"navier_stokes"``), ambos fornecidos pelo OpenCV.
    """
    if not isinstance(imagem, np.ndarray):
        raise TypeError("A imagem deve ser um array NumPy.")

    if imagem.dtype != np.uint8:
        raise TypeError("A imagem deve ser do tipo uint8.")

    if imagem.ndim not in (2, 3) or (
        imagem.ndim == 3 and imagem.shape[2] != 3
    ):
        raise ValueError(
            "A imagem deve ser em escala de cinzentos ou ter 3 canais BGR."
        )

    if not isinstance(mascara, np.ndarray):
        raise TypeError("A máscara deve ser um array NumPy.")

    if mascara.dtype not in (np.dtype(np.uint8), np.dtype(np.bool_)):
        raise TypeError("A máscara deve ser do tipo uint8 ou bool.")

    if mascara.ndim != 2:
        raise ValueError("A máscara deve ter um único canal (H x W).")

    if mascara.shape != imagem.shape[:2]:
        raise ValueError("A máscara deve ter as mesmas dimensões da imagem.")

    if not np.isfinite(raio) or raio <= 0:
        raise ValueError("O raio deve ser um número finito maior que zero.")

    metodos = {
        "telea": cv2.INPAINT_TELEA,
        "navier_stokes": cv2.INPAINT_NS,
    }
    if metodo not in metodos:
        raise ValueError(
            "O método deve ser 'telea' ou 'navier_stokes'."
        )

    limiar = mascara if mascara.dtype == np.bool_ else mascara >= 128
    mascara_cv = np.where(limiar, 255, 0).astype(np.uint8)
    if not np.any(mascara_cv):
        return imagem.copy()

    resultado = cv2.inpaint(
        imagem,
        mascara_cv,
        float(raio),
        metodos[metodo],
    )

    # Mantém exatamente os pixels que não foram selecionados na máscara.
    conhecidos = mascara_cv == 0
    resultado[conhecidos] = imagem[conhecidos]

    return resultado
