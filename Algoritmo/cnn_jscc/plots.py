"""Figuras de entrenamiento y del canal PEC, sin abrir ventanas."""

from pathlib import Path


def region_comparison(folder, regions, result, trained):
    """Ficha de los tres escenarios de una única realización, junto a su entrada."""
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    from .regions import COLORS, SCENARIOS

    def font(size, bold=False):
        for face in (("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "DejaVuSans.ttf")):
            try:
                return ImageFont.truetype(face, size)
            except OSError:
                continue
        return ImageFont.load_default(size=size)

    canvas = Image.new("RGB", (1280, 824), "#f5f8fb")
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, 1280, 90), fill="#142b43")
    name = f"COCO {regions.coco_id}" if regions.coco_id else "Imagen propia"
    model = "Detalle" if regions.config.detail else "CNN-JSCC"
    if not trained:
        model += " sin entrenar"
    draw.text((28, 10), f"Pérdidas de paquetes por región   /   {name}", font=font(27, True), fill="white")
    draw.text((28, 51), f"{model}   ·   {len(result.lost_ids)} de {regions.config.packet_count} paquetes por escenario"
              f"   ·   {result.effective_rate:.2%} de pérdida efectiva   ·   Semilla {result.seed}",
              font=font(19), fill="#c6e5ec")
    titles = ["Entrada procesada", "General", "Objeto", "Fondo"]
    files = [(folder.parent / "entrada_procesada.png", folder.parent / "segmentacion.png")]
    files += [(folder / f"{s}.png", folder / f"mapa_{s}.png") for s in SCENARIOS]
    for col, (title, pair) in enumerate(zip(titles, files)):
        x = 28 + 310 * col
        draw.text((x, 103), title, font=font(21, True), fill="#142b43")
        draw.text((x, 445), "Etiquetas por píxel" if not col else "Paquetes perdidos",
                  font=font(17, True), fill="#43576c")
        for y, path in zip((138, 475), pair):
            with Image.open(path) as image:
                thumb = ImageOps.contain(image, (294, 294), Image.Resampling.LANCZOS)
                canvas.paste(thumb, (x + (294 - thumb.width) // 2, y + (294 - thumb.height) // 2))
    counts = regions.counts
    for i, (key, color) in enumerate(COLORS.items()):
        x = 28 + 185 * i
        draw.rectangle((x, 791, x + 14, 805), fill=color)
        draw.text((x + 22, 784), f"{key.capitalize()} ({counts[key]})", font=font(18), fill="#20334a")
    draw.text((800, 784), "Cada cruz indica un paquete perdido.", font=font(18), fill="#20334a")
    canvas.save(folder / "vista.png")


def training_curve(history, path):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    epochs = [row["epoch"] for row in history]
    warmup = sum(row["stage"] == "sin_perdidas" for row in history)
    with plt.rc_context({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}):
        figure, axis = plt.subplots(figsize=(10, 4.8), layout="constrained")
        for key, color, name in (("train_mse", "#087e80", "Entrenamiento"),
                                 ("val_mse_sin_perdidas", "#285ab6", "Validación sin pérdidas"),
                                 ("val_mse_con_perdidas", "#cc7134", "Validación con borrados")):
            axis.plot(epochs, [row[key] for row in history], color=color, label=name, linewidth=2)
        axis.axvline(warmup + 0.5, color="#8798aa", linestyle="--", linewidth=1, label="Inicio de etapa con borrados")
        axis.set(title="CNN-JSCC: registro de entrenamiento", xlabel="Época", ylabel="Error cuadrático medio (MSE)")
        axis.set_xlim(0.5, len(history) + 0.5)
        axis.grid(alpha=0.2)
        axis.legend(frameon=False, loc="upper right")
        path = Path(path)
        figure.savefig(path, dpi=180)
        figure.savefig(path.with_suffix(".svg"))
        plt.close(figure)
