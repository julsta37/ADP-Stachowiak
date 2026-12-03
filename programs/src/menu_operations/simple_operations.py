import tkinter as tk
from tkinter import messagebox

import numpy as np
from rasterio.crs import CRS
from rasterio.transform import array_bounds
from rasterio.warp import Resampling, calculate_default_transform, reproject

from src.data_service import get_layer, set_layer


def simple_operations():
    layer = get_layer()

    if layer is None:
        return

    window = tk.Toplevel()
    window.title("Zmiana CRS")
    window.geometry("360x140")

    tk.Label(
        window,
        text="Docelowy układ współrzędnych (np. EPSG:2180):",
        wraplength=340,
    ).pack(padx=10, pady=(15, 5))

    destination_crs = tk.StringVar()
    tk.Entry(window, textvariable=destination_crs).pack(padx=10, fill="x")

    def change_crs():
        try:
            source_crs = CRS.from_user_input(layer["crs"])
            target_crs = CRS.from_user_input(destination_crs.get())

            if source_crs == target_crs:
                messagebox.showinfo(
                    "Zmiana CRS",
                    "Raster jest już zapisany w tym układzie współrzędnych.",
                    parent=window,
                )
                return

            transform, width, height = calculate_default_transform(
                source_crs,
                target_crs,
                layer["width"],
                layer["height"],
                *layer["bounds"],
            )

            output = np.zeros(
                (layer["count"], height, width),
                dtype=layer["data"].dtype,
            )
            for band_index in range(layer["count"]):
                reproject(
                    source=layer["data"][band_index],
                    destination=output[band_index],
                    src_transform=layer["transform"],
                    src_crs=source_crs,
                    src_nodata=layer["nodata"],
                    dst_transform=transform,
                    dst_crs=target_crs,
                    dst_nodata=layer["nodata"],
                    resampling=Resampling.nearest,
                )

            updated_layer = layer.copy()
            updated_layer.update(
                data=output,
                crs=target_crs,
                transform=transform,
                bounds=array_bounds(height, width, transform),
                width=width,
                height=height,
            )
            updated_profile = layer["profile"].copy()
            updated_profile.update(
                crs=target_crs,
                transform=transform,
                width=width,
                height=height,
            )
            updated_layer["profile"] = updated_profile
        except Exception as error:
            messagebox.showerror(
                "Błąd zmiany CRS",
                f"Nie udało się zmienić układu współrzędnych:\n{error}",
                parent=window,
            )
            return

        set_layer(updated_layer)
        messagebox.showinfo(
            "Zmiana CRS",
            f"Zmieniono układ współrzędnych na {target_crs}.",
            parent=window,
        )
        window.destroy()

    tk.Button(window, text="Zmień CRS", command=change_crs).pack(pady=12)
