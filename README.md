# Restauração de Imagens

Projeto para experimentar técnicas de restauração em imagens. O fluxo atual cobre ruído sintético sal e pimenta, filtro mediano e preenchimento de danos (*inpainting*) com máscaras manuais.

## Funcionalidades atuais

- `src/processamento.py` carrega, descreve e guarda imagens.
- `src/ruido.py` adiciona ruído sal e pimenta. Com `return_mask=True`, também devolve uma máscara exata dos pixels alterados.
- `src/filtro_mediano.py` aplica um filtro mediano, útil para reduzir ruído sal e pimenta.
- `src/inpainting.py` chama `cv2.inpaint` para preencher as áreas indicadas pela máscara usando Telea ou Navier–Stokes. A implementação matemática dos métodos é fornecida pelo OpenCV.
- `teste_ruido.py` gera imagens ruidosas e guarda as respetivas máscaras.
- `restaurar_inpainting.py` processa os pares de fotografia e máscara configurados no projeto.
- `comparar_inpainting.py` cria pranchas com a fotografia original, a máscara, a sobreposição da máscara e o resultado.

## Máscara de *inpainting*

A máscara é uma imagem de um canal, com as mesmas dimensões da fotografia:

- branco indica os pixels que devem ser reconstruídos;
- preto indica os pixels que devem ser preservados.

`aplicar_inpainting` aceita imagens `uint8` em escala de cinzentos ou BGR e máscaras `uint8` ou booleanas. Em máscaras `uint8`, valores iguais ou superiores a 128 são tratados como dano. Isto reduz o alargamento causado por bordas cinzentas de pincéis suaves. Os pixels fora da máscara são preservados.

As máscaras manuais foram criadas no Photoshop. Para fazer ou corrigir uma máscara:

1. Duplica a fotografia para preservar o original e cria uma camada nova chamada `Máscara`.
2. Preenche a camada com preto. Baixa temporariamente a opacidade para veres a fotografia por baixo.
3. Com um pincel branco, pinta apenas os danos a preencher. Usa preto para corrigir áreas marcadas por engano.
4. Repõe a opacidade a 100% e confirma que o fundo está preto e os danos estão brancos.
5. Exporta a máscara como PNG opaco, sem redimensionar nem recortar. Guarda também o PSD para poderes editar a máscara.

Se estiveres a usar uma máscara de camada ligada à fotografia, `Alt+clique` na miniatura mostra o canal em tons de cinzento. Copia esse canal para um documento em escala de cinzentos com as mesmas dimensões e confirma a orientação antes de exportar. As máscaras normais do Photoshop podem usar preto e branco para controlar a visibilidade das camadas; para o nosso programa, branco tem de indicar dano.

## Pares manuais atuais

| Fotografia | Máscara | Dimensões | Observação |
|---|---|---:|---|
| `dataset/originais/mak.png` | `dataset/mascaras/mask1.png` | 1511 × 1500 | A máscara ainda deixa algumas fissuras sem marcação. |
| `dataset/originais/ishodnoe-izobrazhenie-1024x1005.jpg` | `dataset/mascaras/mask2.png` | 1024 × 1005 | A máscara cobre uma área extensa; o Telea deixa manchas de preenchimento. |

## Ruído sal e pimenta

O ruído sal e pimenta é uma corrupção artificial usada para comparar métodos de restauração. “Sal” substitui pixels por branco; “pimenta” substitui pixels por preto. A intensidade define a fração de pixels alterados e `proporcao_sal` controla a divisão entre os dois tipos.

O gerador conhece os índices que alterou e, por isso, pode criar uma máscara exata. Essa máscara não é um detetor de riscos ou manchas em fotografias reais. A deteção automática de danos reais ficou para uma fase posterior.

`teste_ruido.py` usa intensidades de 2%, 5% e 10%, com `seed=42`, e grava:

- imagens em `dataset/ruido/ruido_2.png`, `ruido_5.png` e `ruido_10.png`;
- máscaras em `dataset/mascaras/mascara_2.png`, `mascara_5.png` e `mascara_10.png`.

Executar este script volta a gerar e substituir esses ficheiros.

## Como executar o fluxo manual

### Interface para demonstração ao vivo

Inicia a interface desktop com os exemplos do projeto:

~~~powershell
python demo.py
~~~

Na interface, as operações podem ser encadeadas. Para demonstrar a remoção de
ruído, aplica primeiro ruído sal e pimenta, depois o filtro mediano e, se
desejares, inpainting com a máscara exata gerada pelo ruído. Também podes
carregar uma fotografia e uma máscara manual. Usa “Reiniciar a partir do
original” para começar outra demonstração.

#### Criar um executável para Windows

Com o ambiente virtual do projeto ativo, instala a ferramenta de build e gera
o executável:

~~~powershell
python -m pip install -r requirements-build.txt
.\build_windows.ps1
~~~

O ficheiro resultante fica em dist/RestauraImagemDemo.exe. As fotografias e
máscaras de exemplo são incluídas no executável.

Executa os comandos a partir da raiz do projeto, com as dependências de `requirements.txt` instaladas:

```powershell
python restaurar_inpainting.py
python comparar_inpainting.py
```

O primeiro script usa Telea com raio 3 e grava os resultados em `results/imagens/inpainting_mask1.png` e `inpainting_mask2.png`. O segundo grava `comparacao_inpainting_mask1.png` e `comparacao_inpainting_mask2.png` na mesma pasta.

Também foram geradas imagens exploratórias com raio 7 para comparar Telea e Navier–Stokes: `inpainting_mask1_telea_r7.png`, `inpainting_mask1_ns_r7.png`, `inpainting_mask2_telea_r7.png` e `inpainting_mask2_ns_r7.png`. Aumentar o raio não removeu os artefactos das áreas largas.

Para regenerar as imagens de ruído e as máscaras exatas correspondentes:

```powershell
python teste_ruido.py
```

## Estado e limitações conhecidas

- As máscaras para os danos das fotografias são manuais. Ainda não existe um detetor automático de manchas, riscos ou rasgos.
- Telea e Navier–Stokes são métodos locais. Funcionam melhor em danos estreitos e áreas pequenas; máscaras grandes podem produzir suavização e artefactos.
- Na execução visual atual, a `mask1` deixa alguns danos fora da seleção e a `mask2` cobre cerca de 17,6% da imagem após o limiar aplicado. Ambas precisam de revisão para melhorar o resultado.
- Os resultados foram inspecionados visualmente. Ainda não há uma bateria de testes automatizados nem imagens limpas de referência para medir numericamente a restauração das duas fotografias antigas.
- `teste_filtro_mediano.py` percorre vários nomes de intensidade, mas atualmente carrega sempre `ruido_2.png`. Corrigir isso é necessário antes de usar esses resultados numa comparação entre intensidades.

## Próximas etapas

1. Refinar as duas máscaras no Photoshop e regenerar os resultados e as pranchas de comparação.
2. Preparar a apresentação com o original, a máscara e o resultado, explicando os limites do método clássico.
3. Depois da apresentação, estudar um detetor próprio para gerar máscaras de danos reais.
