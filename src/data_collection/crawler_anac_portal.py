from __future__ import annotations

import argparse
import concurrent.futures as futures
import re
from pathlib import Path
from urllib.parse import urljoin

import requests

ANAC_INDEX_URL = (
    "https://sistemas.anac.gov.br/dadosabertos/Voos%20e%20opera%C3%A7%C3%B5es%20a%C3%A9reas/"
    "Dados%20Estat%C3%ADsticos%20do%20Transporte%20A%C3%A9reo/"
)


def list_files(index_url: str) -> list[str]:
    response = requests.get(index_url, timeout=120)
    response.raise_for_status()
    hrefs = re.findall(r'href="([^"]+)"', response.text, flags=re.IGNORECASE)
    data_links = [
        urljoin(index_url, href)
        for href in hrefs
        if re.search(r"\.(csv|zip|json)$", href, flags=re.IGNORECASE)
    ]
    return sorted(set(data_links))


def download_one(url: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=300) as response:
        response.raise_for_status()
        with destination.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                if chunk:
                    file.write(chunk)
    return destination


def crawl_anac(output_dir: Path, workers: int, limit: int | None = None) -> list[Path]:
    files = list_files(ANAC_INDEX_URL)
    if limit is not None:
        files = files[:limit]
    print(f"Arquivos identificados no portal: {len(files)}")

    downloaded: list[Path] = []
    with futures.ThreadPoolExecutor(max_workers=workers) as executor:
        future_map = {}
        for url in files:
            target = output_dir / Path(url).name
            future = executor.submit(download_one, url, target)
            future_map[future] = url

        for future in futures.as_completed(future_map):
            url = future_map[future]
            try:
                path = future.result()
                print(f"[OK] {url} -> {path}")
                downloaded.append(path)
            except Exception as exc:  # noqa: BLE001
                print(f"[ERRO] {url} -> {exc}")

    return downloaded


def main() -> None:
    parser = argparse.ArgumentParser(description="Crawler robusto para portal de dados abertos da ANAC.")
    parser.add_argument("--output-dir", default="data/raw/anac/crawler_dump")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    result = crawl_anac(output_dir=output_dir, workers=args.workers, limit=args.limit)
    print(f"Download finalizado. Total com sucesso: {len(result)}")


if __name__ == "__main__":
    main()
