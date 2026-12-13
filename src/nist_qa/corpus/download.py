from datetime import UTC, datetime

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ..config import MAN, T1, P, check, config
from ..logging_utils import log
from .inventory import inspect_pdf, inventory


def download():
    session = requests.Session()
    session.mount(
        "https://",
        HTTPAdapter(
            max_retries=Retry(
                total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504]
            )
        ),
    )
    old = (
        {
            r["document_id"]: r
            for r in pd.read_csv(MAN, keep_default_na=False).to_dict("records")
        }
        if MAN.exists()
        else {}
    )
    data = []
    for s in config("corpus_sources"):
        path = P["raw_data"] / s["local_filename"]
        path.parent.mkdir(parents=True, exist_ok=True)
        previous = old.get(s["document_id"], {})
        d = dict(
            s,
            download_status="FAILED",
            downloaded_at="unknown",
            sha256="",
            page_count="",
            file_size_bytes="",
        )
        data.append(d)
        try:
            if not path.exists():
                tmp = path.with_suffix(".part")
                for url in dict.fromkeys(
                    [s["source_url"], s.get("alternate_url", s["source_url"])]
                ):
                    try:
                        r = session.get(url, timeout=(10, 90))
                        r.raise_for_status()
                        check(
                            r.url.startswith("https://nvlpubs.nist.gov/"),
                            "Unexpected redirect",
                        )
                        tmp.write_bytes(r.content)
                        inspect_pdf(tmp)
                        tmp.rename(path)
                        d.update(
                            downloaded_at=datetime.now(UTC).isoformat(),
                            resolved_url=r.url,
                        )
                        break
                    except (
                        OSError,
                        RuntimeError,
                        ValueError,
                        requests.RequestException,
                    ):
                        log.exception("Download failed %s", url)
            info = inspect_pdf(path)
            if previous.get("sha256") == info["sha256"]:
                d.update(
                    downloaded_at=previous["downloaded_at"],
                    resolved_url=previous.get("resolved_url", "unknown"),
                )
            d.update(info, download_status="VALID_PDF")
        except (OSError, RuntimeError, ValueError, requests.RequestException):
            log.exception("Inspect or manually supply %s", path)
    df = pd.DataFrame(data)
    for dest in [MAN, T1 / "corpus_inventory.csv"]:
        df.to_csv(dest, index=False)
    print(df.to_string(index=False))
    inventory()
