
from typing import Literal, overload

import numpy as np
from numpy.typing import NDArray


ImageArray = NDArray[np.uint8]
MaskArray = NDArray[np.uint8]


@overload
def adicionar_ruido_sal_pimenta(
    imagem: ImageArray,
    intensidade: float = 0.05,
    proporcao_sal: float = 0.5,
    seed: int | None = None,
    *,
    return_mask: Literal[False] = False,
) -> ImageArray: ...


@overload
def adicionar_ruido_sal_pimenta(
    imagem: ImageArray,
    intensidade: float = 0.05,
    proporcao_sal: float = 0.5,
    seed: int | None = None,
    *,
    return_mask: Literal[True],
) -> tuple[ImageArray, MaskArray]: ...


def adicionar_ruido_sal_pimenta(
    imagem: ImageArray,
    intensidade: float = 0.05,
    proporcao_sal: float = 0.5,
    seed: int | None = None,
    *,
    return_mask: bool = False,
) -> ImageArray | tuple[ImageArray, MaskArray]:
    """Adiciona ruído sal e pimenta e, opcionalmente, devolve a máscara.

    Os pixels não nulos da máscara indicam exatamente onde foi introduzido
    ruído. A máscara tem um canal e usa 255 para os pixels alterados.
    """

    if not 0 <= intensidade <= 1:
        raise ValueError(
            "A intensidade deve estar entre 0 e 1."
        )

    if not 0 <= proporcao_sal <= 1:
        raise ValueError(
            "A proporção deve estar entre 0 e 1."
        )

    imagem_ruidosa = imagem.copy()

    altura, largura = imagem.shape[:2]
    total_pixels = altura * largura

    quantidade = int(total_pixels * intensidade)

    rng = np.random.default_rng(seed)

    indices = rng.choice(
        total_pixels,
        size=quantidade,
        replace=False
    )

    mascara = np.zeros((altura, largura), dtype=np.uint8)
    mascara.flat[indices] = 255

    quantidade_sal = int(
        quantidade * proporcao_sal
    )

    indices_sal = indices[:quantidade_sal]
    indices_pimenta = indices[quantidade_sal:]

    imagem_plana = imagem_ruidosa.reshape(
        total_pixels, -1
    )

    imagem_plana[indices_sal] = 255
    imagem_plana[indices_pimenta] = 0

    if return_mask:
        return imagem_ruidosa, mascara

    return imagem_ruidosa
