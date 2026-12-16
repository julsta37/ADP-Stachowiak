import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

from src.data_service import get_layer


def show_layer():
    layer = get_layer()

    if layer is None:
        return

    data = np.asarray(layer["data"])
    if data.ndim != 3 or data.shape[0] == 0:
        return

    figure = plt.figure("Warstwa rastrowa")
    figure.clear()

    is_dominant_channel_classification = (
        layer.get("classification") == "dominant_channel" and data.shape[0] == 1
    )
    if is_dominant_channel_classification:
        class_colors = ["#808080", "#e53935", "#43a047", "#1e88e5"]
        class_labels = [
            "0 - remis / NoData",
            "1 - czerwony",
            "2 - zielony",
            "3 - niebieski",
        ]
        color_map = ListedColormap(class_colors)
        normalization = BoundaryNorm(np.arange(-0.5, 4.5), color_map.N)

        plt.imshow(
            data[0],
            cmap=color_map,
            norm=normalization,
            origin="upper",
            interpolation="nearest",
        )
        plt.legend(
            handles=[
                Patch(facecolor=color, label=label)
                for color, label in zip(class_colors, class_labels)
            ],
            loc="upper right",
        )
        plt.axis("off")
        plt.tight_layout()
        plt.show()
        return

    nodata = layer.get("nodata")

    def stretch(band):
        band = band.astype(float)
        valid = np.isfinite(band)
        if nodata is not None:
            valid &= band != nodata
        if not np.any(valid):
            return np.zeros(band.shape, dtype=float)

        low, high = np.percentile(band[valid], (2, 98))
        if high <= low:
            high = low + 1
        result = np.zeros(band.shape, dtype=float)
        result[valid] = np.clip((band[valid] - low) / (high - low), 0, 1)
        return result

    if data.shape[0] >= 3:
        # Dla danych wielopasmowych pokaż trzy pierwsze pasma jako RGB.
        image = np.dstack([stretch(data[index]) for index in range(3)])
        cmap = None
    else:
        image = stretch(data[0])
        cmap = "gray"

    plt.imshow(image, cmap=cmap, origin="upper")
    plt.axis("off")
    plt.tight_layout()
    plt.show()
