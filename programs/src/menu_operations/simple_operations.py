import tkinter as tk
from tkinter import messagebox

import numpy as np
from rasterio.crs import CRS
from rasterio.transform import array_bounds
from rasterio.warp import Resampling, calculate_default_transform, reproject

from src.data_service import get_layer, set_layer
from src.menu_operations.show_layer import show_layer


def classify_dominant_channel(data, nodata=None):
    data = np.asarray(data)
    if data.ndim != 3 or data.shape[0] < 3:
        raise ValueError("Raster musi zawierać co najmniej trzy pasma RGB.")

    red, green, blue = data[:3]
    valid = np.isfinite(red) & np.isfinite(green) & np.isfinite(blue)
    if nodata is not None:
        valid &= (red != nodata) & (green != nodata) & (blue != nodata)

    conditions = [
        valid & (red > green) & (red > blue),
        valid & (green > red) & (green > blue),
        valid & (blue > red) & (blue > green),
    ]
    return np.select(conditions, [1, 2, 3], default=0).astype(np.uint8)


def apply_crs():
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

    tk.Button(window, text="Zmień CRS", command=apply_crs).pack(pady=12)


def simple_operations():
    if get_layer() is None:
        return

    window = tk.Toplevel()
    window.title("Operacje")
    window.geometry("280x150")

    tk.Label(window, text="Wybierz operację:").pack(pady=(15, 5))

    def choose_crs():
        window.destroy()
        apply_crs()

    def choose_classification():
        window.destroy()
        classify_raster()

    tk.Button(window, text="Zmiana CRS", command=choose_crs).pack(pady=5)
    tk.Button(
        window,
        text="Klasyfikacja obrazu RGB",
        command=choose_classification,
    ).pack(pady=5)


def classify_raster():
    layer = get_layer()

    if layer is None:
        return

    try:
        classified = classify_dominant_channel(layer["data"], layer["nodata"])
    except ValueError as error:
        messagebox.showerror("Błąd klasyfikacji", str(error))
        return

    updated_layer = layer.copy()
    updated_layer.update(
        data=classified[np.newaxis, ...],
        count=1,
        dtype=("uint8",),
        nodata=0,
        classification="dominant_channel",
    )
    updated_profile = layer["profile"].copy()
    updated_profile.update(count=1, dtype="uint8", nodata=0)
    updated_layer["profile"] = updated_profile

    set_layer(updated_layer)
    show_layer()
