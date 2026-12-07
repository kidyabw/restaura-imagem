"""Cria comparações visuais do original, máscara e resultado do inpainting.

Executar a partir da raiz do projeto:
    python comparar_inpainting.py
"""

from pathlib import Path

import cv2
import numpy as np


PARES = (
    (
        "mask1",
        Path("dataset/originais/mak.png"),
        Path("dataset/mascaras/mask1.png"),
        Path("results/imagens/inpainting_mask1.png"),
    ),
    (
        "mask2",
        Path("dataset/originais/ishodnoe-izobrazhenie-1024x1005.jpg"),
        Path("dataset/mascaras/mask2.png"),
        Path("results/imagens/inpainting_mask2.png"),
    ),
)

LARGURA_PAINEL = 600
ALTURA_CABECALHO = 48
ALTURA_TITULO = 54
ALTURA_RODAPE = 42
ESPACO = 14


def _carregar(caminho: Path, modo: int) -> np.ndarray:
    imagem = cv2.imread(str(caminho), modo)
    if imagem is None:
        raise FileNotFoundError(f"Não foi possível abrir: {caminho}")
    return imagem


def _escrever_texto_centrado(
    imagem: np.ndarray,
    texto: str,
    y: int,
    escala: float = 0.65,
) -> None:
    fonte = cv2.FONT_HERSHEY_SIMPLEX
    (largura_texto, altura_texto), _ = cv2.getTextSize(texto, fonte, escala, 1)
    x = max((imagem.shape[1] - largura_texto) // 2, 8)
    cv2.putText(
        imagem,
        texto,
        (x, y),
        fonte,
        escala,
        (245, 245, 245),
        1,
        cv2.LINE_AA,
    )


def criar_comparacao(
    nome: str,
    caminho_original: Path,
    caminho_mascara: Path,
    caminho_resultado: Path,
) -> Path:
    original = _carregar(caminho_original, cv2.IMREAD_COLOR)
    mascara = _carregar(caminho_mascara, cv2.IMREAD_GRAYSCALE)
    resultado = _carregar(caminho_resultado, cv2.IMREAD_COLOR)

    if original.shape[:2] != mascara.shape or original.shape != resultado.shape:
        raise ValueError(
            f"Dimensões incompatíveis no par {nome}: "
            f"original={original.shape[:2]}, mascara={mascara.shape}, "
            f"resultado={resultado.shape[:2]}"
        )

    binaria = np.where(mascara >= 128, 255, 0).astype(np.uint8)
    altura, largura = original.shape[:2]
    escala = min(LARGURA_PAINEL / largura, 1.0)
    largura_redimensionada = round(largura * escala)
    altura_redimensionada = round(altura * escala)
    tamanho = (largura_redimensionada, altura_redimensionada)

    original = cv2.resize(original, tamanho, interpolation=cv2.INTER_AREA)
    resultado = cv2.resize(resultado, tamanho, interpolation=cv2.INTER_AREA)
    binaria = cv2.resize(binaria, tamanho, interpolation=cv2.INTER_NEAREST)

    mascara_rgb = cv2.cvtColor(binaria, cv2.COLOR_GRAY2BGR)
    sobreposicao = original.copy()
    selecionados = binaria > 0
    vermelho = np.zeros_like(sobreposicao)
    vermelho[:, :, 2] = 255
    misturado = cv2.addWeighted(sobreposicao, 0.65, vermelho, 0.35, 0)
    sobreposicao[selecionados] = misturado[selecionados]

    titulos = ("Original", "Máscara", "Máscara sobreposta", "Resultado Telea")
    imagens = (original, mascara_rgb, sobreposicao, resultado)
    paineis = []
    for titulo, conteudo in zip(titulos, imagens):
        painel = np.full(
            (ALTURA_CABECALHO + altura_redimensionada, largura_redimensionada, 3),
            (45, 45, 45),
            dtype=np.uint8,
        )
        _escrever_texto_centrado(painel, titulo, 32)
        painel[ALTURA_CABECALHO:] = conteudo
        paineis.append(painel)

    largura_canvas = 2 * ESPACO + len(paineis) * largura_redimensionada + (
        len(paineis) - 1
    ) * ESPACO
    altura_canvas = ALTURA_TITULO + ALTURA_CABECALHO + altura_redimensionada + ALTURA_RODAPE
    canvas = np.full((altura_canvas, largura_canvas, 3), (32, 32, 32), dtype=np.uint8)
    _escrever_texto_centrado(canvas, f"Inpainting — {nome}", 36, 0.8)

    y = ALTURA_TITULO
    for indice, painel in enumerate(paineis):
        x = ESPACO + indice * (largura_redimensionada + ESPACO)
        canvas[y : y + painel.shape[0], x : x + painel.shape[1]] = painel

    _escrever_texto_centrado(
        canvas,
        "Branco na máscara = preencher | Telea, raio 3",
        altura_canvas - 12,
        0.55,
    )

    caminho_saida = Path("results/imagens") / f"comparacao_inpainting_{nome}.png"
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(caminho_saida), canvas):
        raise IOError(f"Não foi possível guardar: {caminho_saida}")
    return caminho_saida


for par in PARES:
    print(criar_comparacao(*par))
