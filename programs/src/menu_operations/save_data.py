import rasterio
from tkinter import filedialog, messagebox

from src.data_service import get_layer


def save_data():
    layer = get_layer()

    if layer is None:
        return

    path = filedialog.asksaveasfilename(
        title="Zapisz warstwę",
        defaultextension=".tif",
        filetypes=[
            ("GeoTIFF", "*.tif *.tiff"),
        ],
    )

    if not path:
        return

    try:
        with rasterio.open(
            path,
            "w",
            driver="GTiff",
            height=layer["height"],
            width=layer["width"],
            count=layer["count"],
            dtype=layer["data"].dtype,
            crs=layer["crs"],
            transform=layer["transform"],
            nodata=layer["nodata"],
        ) as dataset:
            dataset.write(layer["data"])

        messagebox.showinfo(
            "Zapisano plik",
            "Warstwa została zapisana poprawnie."
        )

    except Exception:
        messagebox.showwarning(
            "Błąd zapisu",
            "Nie udało się zapisać warstwy."
        )
