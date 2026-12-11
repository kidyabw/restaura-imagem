"""Interface desktop para demonstrar as tecnicas do projeto.

Executar a partir da raiz do projeto:
    python demo.py
"""

from __future__ import annotations

import base64
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np

from src.filtro_mediano import aplicar_filtro_mediano
from src.inpainting import aplicar_inpainting
from src.processamento import carregar_imagem
from src.ruido import adicionar_ruido_sal_pimenta


ROOT_DIR = Path(__file__).resolve().parent

SAMPLE_PAIRS = (
    (
        "mak.png",
        ROOT_DIR / "dataset" / "originais" / "mak.png",
        ROOT_DIR / "dataset" / "mascaras" / "mask1.png",
    ),
    (
        "Fotografia antiga (1024 x 1005)",
        ROOT_DIR / "dataset" / "originais" / "ishodnoe-izobrazhenie-1024x1005.jpg",
        ROOT_DIR / "dataset" / "mascaras" / "mask2.png",
    ),
)

MODE_NOISE = "Adicionar ruido sal e pimenta"
MODE_MEDIAN = "Aplicar filtro mediano"
MODE_INPAINT = "Preencher danos (inpainting)"
MODES = (MODE_NOISE, MODE_MEDIAN, MODE_INPAINT)

BG = "#f2f5f7"
INK = "#182630"
MUTED = "#61717d"
ACCENT = "#177d78"
PANEL = "#ffffff"


class ImageRestorationDemo:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Restauração de Imagens | Demonstração")
        self.root.geometry("1180x780")
        self.root.minsize(940, 650)
        self.root.configure(bg=BG)

        self.original_image: np.ndarray | None = None
        self.current_image: np.ndarray | None = None
        self.last_input_image: np.ndarray | None = None
        self.result_image: np.ndarray | None = None
        self.generated_mask: np.ndarray | None = None
        self.manual_mask: np.ndarray | None = None
        self.manual_mask_path: Path | None = None
        self.step_count = 0
        self.original_path: Path | None = None
        self.input_photo: tk.PhotoImage | None = None
        self.result_photo: tk.PhotoImage | None = None

        self.mode_var = tk.StringVar(value=MODE_NOISE)
        self.sample_var = tk.StringVar()
        self.noise_percent_var = tk.StringVar(value="5")
        self.kernel_var = tk.StringVar(value="3")
        self.radius_var = tk.StringVar(value="3")
        self.method_var = tk.StringVar(value="Telea")
        self.use_manual_mask_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(
            value="Escolha uma operação. Sugestão: ruído, filtro mediano e inpainting."
        )

        self._configure_style()
        self._build_ui()
        self._load_first_sample()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=INK, font=("Segoe UI", 10))
        style.configure("Muted.TLabel", foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Title.TLabel", foreground=INK, font=("Segoe UI", 15, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=(9, 6))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(10, 8))
        style.map("Accent.TButton", background=[("active", "#126a66")])
        style.configure("TCombobox", padding=5)

    def _build_ui(self) -> None:
        header = tk.Frame(self.root, bg=INK, padx=22, pady=17)
        header.pack(fill="x")
        tk.Label(
            header,
            text="RESTAURAÇÃO DE IMAGENS",
            bg=INK,
            fg="#ffffff",
            font=("Segoe UI", 17, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Demonstração interativa: ruído, filtro mediano e preenchimento de danos",
            bg=INK,
            fg="#c7d5dc",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(4, 0))

        content = ttk.Frame(self.root, padding=(18, 15, 18, 10))
        content.pack(fill="both", expand=True)

        controls = ttk.Frame(content, padding=14)
        controls.configure(relief="solid")
        controls.pack(side="left", fill="y")
        controls.configure(width=290)
        controls.pack_propagate(False)

        ttk.Label(controls, text="Imagem de demonstração", style="Title.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        self.sample_combo = ttk.Combobox(
            controls,
            textvariable=self.sample_var,
            state="readonly",
            values=[name for name, image_path, _ in SAMPLE_PAIRS if image_path.exists()],
        )
        self.sample_combo.pack(fill="x")
        self.sample_combo.bind("<<ComboboxSelected>>", self._sample_selected)

        ttk.Button(
            controls, text="Abrir outra imagem...", command=self._choose_image
        ).pack(fill="x", pady=(8, 15))

        ttk.Separator(controls).pack(fill="x", pady=(0, 14))
        ttk.Label(controls, text="Operação", style="Title.TLabel").pack(anchor="w")
        self.mode_combo = ttk.Combobox(
            controls,
            textvariable=self.mode_var,
            state="readonly",
            values=MODES,
        )
        self.mode_combo.pack(fill="x", pady=(7, 11))
        self.mode_combo.bind("<<ComboboxSelected>>", self._mode_selected)

        self.parameter_frame = ttk.Frame(controls)
        self.parameter_frame.pack(fill="x")
        self._render_parameters()

        ttk.Separator(controls).pack(fill="x", pady=14)
        ttk.Button(
            controls,
            text="Aplicar operação",
            style="Accent.TButton",
            command=self._apply_operation,
        ).pack(fill="x")
        ttk.Button(
            controls,
            text="Reiniciar a partir do original",
            command=self._reset,
        ).pack(fill="x", pady=(7, 0))
        ttk.Button(
            controls,
            text="Guardar resultado...",
            command=self._save_result,
        ).pack(fill="x", pady=(7, 0))

        ttk.Label(
            controls,
            text="As operações podem ser encadeadas. Reinicie para voltar à imagem original.",
            style="Muted.TLabel",
            wraplength=255,
            justify="left",
        ).pack(anchor="w", pady=(15, 0))

        preview_area = ttk.Frame(content)
        preview_area.pack(side="left", fill="both", expand=True, padx=(16, 0))
        preview_area.columnconfigure(0, weight=1)
        preview_area.columnconfigure(1, weight=1)
        preview_area.rowconfigure(0, weight=1)

        self.input_preview = self._make_preview_card(preview_area, "Entrada da operação")
        self.input_preview.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self.result_preview = self._make_preview_card(preview_area, "Resultado")
        self.result_preview.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

        status = ttk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="w",
            padding=(18, 8),
            style="Muted.TLabel",
        )
        status.pack(fill="x", side="bottom")

    def _make_preview_card(self, parent: ttk.Frame, title: str) -> ttk.Frame:
        card = tk.Frame(parent, bg=PANEL, padx=10, pady=10, highlightthickness=1)
        card.configure(highlightbackground="#dce3e8")
        tk.Label(
            card,
            text=title,
            bg=PANEL,
            fg=INK,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", pady=(0, 8))
        image_label = tk.Label(
            card,
            text="Carregue uma imagem para começar",
            bg="#f7f9fa",
            fg=MUTED,
            font=("Segoe UI", 10),
            justify="center",
            wraplength=390,
        )
        image_label.pack(fill="both", expand=True)
        card.image_label = image_label  # type: ignore[attr-defined]
        return card

    def _render_parameters(self) -> None:
        for child in self.parameter_frame.winfo_children():
            child.destroy()

        mode = self.mode_var.get()
        if mode == MODE_NOISE:
            ttk.Label(self.parameter_frame, text="Intensidade do ruído (%)").pack(
                anchor="w"
            )
            ttk.Spinbox(
                self.parameter_frame,
                from_=0,
                to=50,
                increment=1,
                textvariable=self.noise_percent_var,
                width=9,
            ).pack(anchor="w", pady=(4, 5))
            ttk.Label(
                self.parameter_frame,
                text="Seed fixa para repetir o mesmo exemplo.",
                style="Muted.TLabel",
                wraplength=250,
            ).pack(anchor="w")
        elif mode == MODE_MEDIAN:
            ttk.Label(self.parameter_frame, text="Tamanho da janela (ímpar)").pack(
                anchor="w"
            )
            ttk.Spinbox(
                self.parameter_frame,
                from_=3,
                to=15,
                increment=2,
                textvariable=self.kernel_var,
                width=9,
            ).pack(anchor="w", pady=(4, 5))
            ttk.Label(
                self.parameter_frame,
                text="Valores maiores suavizam mais a imagem.",
                style="Muted.TLabel",
                wraplength=250,
            ).pack(anchor="w")
        else:
            ttk.Label(self.parameter_frame, text="Método").pack(anchor="w")
            ttk.Combobox(
                self.parameter_frame,
                textvariable=self.method_var,
                state="readonly",
                values=("Telea", "Navier-Stokes"),
            ).pack(fill="x", pady=(4, 10))

            ttk.Label(self.parameter_frame, text="Raio do preenchimento").pack(
                anchor="w"
            )
            ttk.Spinbox(
                self.parameter_frame,
                from_=0.5,
                to=15,
                increment=0.5,
                textvariable=self.radius_var,
                width=9,
            ).pack(anchor="w", pady=(4, 9))

            ttk.Button(
                self.parameter_frame,
                text="Carregar máscara manual...",
                command=self._choose_mask,
            ).pack(fill="x")
            mask_name = (
                self.manual_mask_path.name
                if self.manual_mask_path is not None
                else "Nenhuma máscara manual carregada"
            )
            ttk.Label(
                self.parameter_frame,
                text=mask_name,
                style="Muted.TLabel",
                wraplength=250,
            ).pack(anchor="w", pady=(4, 6))
            ttk.Checkbutton(
                self.parameter_frame,
                text="Preferir máscara manual",
                variable=self.use_manual_mask_var,
            ).pack(anchor="w")
            ttk.Label(
                self.parameter_frame,
                text="Após gerar ruído, a máscara exata é usada automaticamente.",
                style="Muted.TLabel",
                wraplength=250,
            ).pack(anchor="w", pady=(5, 0))

    def _mode_selected(self, _event: tk.Event | None = None) -> None:
        self._render_parameters()

    def _load_first_sample(self) -> None:
        available = [
            (name, image_path, mask_path)
            for name, image_path, mask_path in SAMPLE_PAIRS
            if image_path.exists()
        ]
        self.sample_combo.configure(values=[name for name, _, _ in available])
        if available:
            name, image_path, mask_path = available[0]
            self.sample_var.set(name)
            self._load_image(image_path, mask_path)

    def _sample_selected(self, _event: tk.Event | None = None) -> None:
        selected = self.sample_var.get()
        for name, image_path, mask_path in SAMPLE_PAIRS:
            if name == selected:
                self._load_image(image_path, mask_path)
                return

    def _choose_image(self) -> None:
        path = filedialog.askopenfilename(
            title="Escolher imagem",
            initialdir=str(ROOT_DIR / "dataset" / "originais"),
            filetypes=(
                ("Imagens", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"),
                ("Todos os ficheiros", "*.*"),
            ),
        )
        if path:
            self.sample_var.set(f"Imagem personalizada: {Path(path).name}")
            self._load_image(Path(path), None)

    def _load_image(self, image_path: Path, mask_path: Path | None) -> None:
        try:
            image = carregar_imagem(image_path)
        except (FileNotFoundError, ValueError, cv2.error) as error:
            messagebox.showerror("Erro ao carregar imagem", str(error))
            return

        self.original_path = image_path
        self.original_image = image.copy()
        self.current_image = image.copy()
        self.last_input_image = None
        self.result_image = None
        self.generated_mask = None
        self.manual_mask = None
        self.manual_mask_path = None
        self.step_count = 0
        self.use_manual_mask_var.set(False)

        if mask_path is not None and mask_path.exists():
            mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
            if mask is not None and mask.shape == image.shape[:2]:
                self.manual_mask = mask
                self.manual_mask_path = mask_path

        self._render_parameters()
        self._show_input(image)
        self._clear_result()
        height, width = image.shape[:2]
        self.status_var.set(
            f"Imagem carregada: {image_path.name} ({width} x {height})."
        )

    def _choose_mask(self) -> None:
        if self.original_image is None:
            messagebox.showinfo("Carregar imagem", "Carregue uma imagem primeiro.")
            return
        path = filedialog.askopenfilename(
            title="Escolher máscara",
            initialdir=str(ROOT_DIR / "dataset" / "mascaras"),
            filetypes=(
                ("Imagens", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"),
                ("Todos os ficheiros", "*.*"),
            ),
        )
        if not path:
            return
        mask_path = Path(path)
        mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
        if mask is None:
            messagebox.showerror("Máscara inválida", "Não foi possível ler a máscara.")
            return
        if mask.shape != self.original_image.shape[:2]:
            messagebox.showerror(
                "Dimensões incompatíveis",
                "A máscara precisa de ter as mesmas dimensões da imagem.",
            )
            return
        self.manual_mask = mask
        self.manual_mask_path = mask_path
        self.use_manual_mask_var.set(True)
        self._render_parameters()
        self.status_var.set(f"Máscara manual carregada: {mask_path.name}.")

    def _apply_operation(self) -> None:
        if self.current_image is None:
            messagebox.showinfo("Carregar imagem", "Carregue uma imagem primeiro.")
            return

        input_image = self.current_image.copy()
        mode = self.mode_var.get()
        try:
            if mode == MODE_NOISE:
                percentage = int(self.noise_percent_var.get())
                if not 0 <= percentage <= 50:
                    raise ValueError("A intensidade deve estar entre 0 e 50%.")
                result, mask = adicionar_ruido_sal_pimenta(
                    input_image,
                    intensidade=percentage / 100,
                    seed=42,
                    return_mask=True,
                )
                self.generated_mask = mask
                description = f"Ruído sal e pimenta aplicado ({percentage}%)."
            elif mode == MODE_MEDIAN:
                kernel = int(self.kernel_var.get())
                result = aplicar_filtro_mediano(input_image, kernel)
                description = f"Filtro mediano aplicado (janela {kernel} x {kernel})."
            else:
                radius = float(self.radius_var.get())
                if self.generated_mask is not None and not self.use_manual_mask_var.get():
                    mask = self.generated_mask
                    mask_description = "máscara exata do ruído"
                elif self.manual_mask is not None:
                    mask = self.manual_mask
                    mask_description = (
                        self.manual_mask_path.name
                        if self.manual_mask_path is not None
                        else "máscara manual"
                    )
                elif self.generated_mask is not None:
                    mask = self.generated_mask
                    mask_description = "máscara exata do ruído"
                else:
                    raise ValueError(
                        "Carregue uma máscara manual ou aplique ruído primeiro."
                    )
                method = {
                    "Telea": "telea",
                    "Navier-Stokes": "navier_stokes",
                }[self.method_var.get()]
                result = aplicar_inpainting(
                    input_image,
                    mask,
                    raio=radius,
                    metodo=method,
                )
                description = (
                    f"Inpainting {self.method_var.get()} aplicado com "
                    f"{mask_description}."
                )
        except (ValueError, TypeError, cv2.error) as error:
            messagebox.showerror("Não foi possível aplicar a operação", str(error))
            return

        self.last_input_image = input_image
        self.current_image = result.copy()
        self.result_image = result
        self.step_count += 1
        self._show_input(input_image)
        self._show_result(result)
        self.status_var.set(f"Etapa {self.step_count}: {description}")

    def _reset(self) -> None:
        if self.original_image is None:
            return
        self.current_image = self.original_image.copy()
        self.last_input_image = None
        self.result_image = None
        self.generated_mask = None
        self.step_count = 0
        self.use_manual_mask_var.set(False)
        self._show_input(self.original_image)
        self._clear_result()
        self.status_var.set(
            "Demonstração reiniciada. A máscara manual carregada continua disponível."
        )

    def _save_result(self) -> None:
        if self.result_image is None:
            messagebox.showinfo(
                "Sem resultado", "Aplique uma operação antes de guardar o resultado."
            )
            return
        path = filedialog.asksaveasfilename(
            title="Guardar resultado",
            defaultextension=".png",
            initialfile="resultado_restauracao.png",
            filetypes=(("Imagem PNG", "*.png"), ("Imagem JPEG", "*.jpg")),
        )
        if not path:
            return
        if not cv2.imwrite(path, self.result_image):
            messagebox.showerror("Erro ao guardar", "Não foi possível guardar a imagem.")
            return
        self.status_var.set(f"Resultado guardado em: {path}")

    def _to_photo(self, image: np.ndarray) -> tk.PhotoImage:
        if image.ndim == 2:
            display_image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            display_image = image

        height, width = display_image.shape[:2]
        scale = min(470 / width, 545 / height, 1.0)
        if scale < 1:
            display_image = cv2.resize(
                display_image,
                (max(1, round(width * scale)), max(1, round(height * scale))),
                interpolation=cv2.INTER_AREA,
            )
        success, encoded = cv2.imencode(".png", display_image)
        if not success:
            raise ValueError("Não foi possível preparar a pré-visualização.")
        data = base64.b64encode(encoded.tobytes()).decode("ascii")
        return tk.PhotoImage(data=data)

    def _show_input(self, image: np.ndarray) -> None:
        photo = self._to_photo(image)
        label = self.input_preview.image_label  # type: ignore[attr-defined]
        label.configure(image=photo, text="")
        self.input_photo = photo

    def _show_result(self, image: np.ndarray) -> None:
        photo = self._to_photo(image)
        label = self.result_preview.image_label  # type: ignore[attr-defined]
        label.configure(image=photo, text="")
        self.result_photo = photo

    def _clear_result(self) -> None:
        label = self.result_preview.image_label  # type: ignore[attr-defined]
        label.configure(image="", text="Selecione uma operação e clique em Aplicar")
        self.result_photo = None


def main() -> None:
    root = tk.Tk()
    ImageRestorationDemo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
