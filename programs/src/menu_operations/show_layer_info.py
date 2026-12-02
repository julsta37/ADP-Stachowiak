from pyproj import CRS
from rasterio.transform import array_bounds
from tkinter import messagebox

from src.data_service import get_layer


def show_layer_info():
    layer = get_layer()

    if layer is None:
        return

    profile = layer["profile"]
    bounds = array_bounds(
        profile["height"],
        profile["width"],
        profile["transform"],
    )
    crs = profile["crs"]
    crs_name = CRS.from_user_input(crs).name if crs else "Brak"

    info = (
        f"Wymiary rastra: {profile['width']} × {profile['height']} pikseli\n"
        f"Liczba pasm: {profile['count']}\n"
        f"Typ danych: {profile['dtype']}\n"
        f"Układ współrzędnych: {crs_name}\n"
        f"Zasięg: {bounds}\n"
        f"Wartość NoData: {profile['nodata']}"
    )

    messagebox.showinfo(
        "Informacje o warstwie",
        info
    )
