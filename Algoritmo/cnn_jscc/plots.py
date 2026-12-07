"""Figuras estáticas de los registros de entrenamiento, sin abrir ventanas."""

from pathlib import Path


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
