from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

SOURCES = {
    "grid3_health_facilities_v4.gpkg": (
        "https://data.humdata.org/dataset/8fc250b2-5805-4f7a-8818-031efab5b36c/"
        "resource/68a37a8f-80ef-4b80-a343-da8bf54c4d62/download/"
        "grid3_nga_health_facility_v4.gpkg"
    ),
    "grid3_health_facilities_v4_release_notes.pdf": (
        "https://data.humdata.org/dataset/8fc250b2-5805-4f7a-8818-031efab5b36c/"
        "resource/c0946946-0d0f-4a65-b822-0506234c252b/download/"
        "grid3-nga-health-facilities-v4.0-data-release-notes.pdf"
    ),
    "nigeria_adm2.geojson": (
        "https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/9469f09/"
        "releaseData/gbOpen/NGA/ADM2/geoBoundaries-NGA-ADM2.geojson"
    ),
    "nigeria_adm1.geojson": (
        "https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/9469f09/"
        "releaseData/gbOpen/NGA/ADM1/geoBoundaries-NGA-ADM1.geojson"
    ),
    "nga_pop_2024_cn_1km.tif": (
        "https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2024/"
        "NGA/v1/1km_ua/constrained/nga_pop_2024_CN_1km_R2025A_UA_v1.tif"
    ),
}


def download(name: str, url: str) -> None:
    path = RAW / name
    if path.exists() and path.stat().st_size > 0:
        print(f"Exists: {name} ({path.stat().st_size / 1_000_000:.1f} MB)")
        return

    print(f"Downloading: {name}")
    response = requests.get(url, stream=True, timeout=120)
    response.raise_for_status()

    with path.open("wb") as handle:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                handle.write(chunk)

    print(f"Saved: {name} ({path.stat().st_size / 1_000_000:.1f} MB)")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        download(name, url)


if __name__ == "__main__":
    main()
