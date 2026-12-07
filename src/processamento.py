import cv2
import numpy as np

from pathlib import Path
from numpy.typing import NDArray

ImageArray = NDArray[np.uint8]


def carregar_imagem(image_path, grayscale=False): # type: ignore
    """
    Carrega uma imagem e verifica se foi lida correctamente.
    """

    image_path = Path(image_path) # pyright: ignore[reportUnknownArgumentType]

    if not image_path.exists():
        raise FileNotFoundError(
            f"Imagem não encontrada: {image_path}"
        )

    if grayscale:
        image = cv2.imread( # type: ignore
            str(image_path),
            cv2.IMREAD_GRAYSCALE # type: ignore
        )
    else:
        image = cv2.imread( # type: ignore
            str(image_path),
            cv2.IMREAD_COLOR # type: ignore
        )

    if image is None:
        raise ValueError(
            "Não foi possível carregar a imagem."
        )

    return image # type: ignore


def get_imagem_info(image): # type: ignore
    """
    Obtém informações técnicas da imagem.
    """

    height, width = image.shape[:2] # type: ignore

    channels = 1 if image.ndim == 2 else image.shape[2] # type: ignore

    return {
        "width": width,
        "height": height,
        "channels": channels,
        "dtype": str(image.dtype), # type: ignore
        "shape": image.shape # type: ignore
    }


def salvar_imagem(image, output_path): # type: ignore
    """
    Guarda uma imagem no caminho especificado.
    """

    output_path = Path(output_path) # type: ignore

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    success = cv2.imwrite( # type: ignore
        str(output_path),
        image # type: ignore
    )

    if not success:
        raise IOError(
            "Não foi possível guardar a imagem."
        )

    return output_path
