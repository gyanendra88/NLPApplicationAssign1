import platform
import shutil
import sys
from importlib.metadata import version

import psutil
import torch

from .config import ROOT, P


def environment():
    gpu = torch.cuda.is_available()
    return {
        "python": sys.version,
        "os": platform.platform(),
        "cpu": platform.processor() or platform.machine(),
        "cores": psutil.cpu_count(),
        "available_ram": psutil.virtual_memory().available,
        "total_ram": psutil.virtual_memory().total,
        "gpu": torch.cuda.get_device_name() if gpu else None,
        "gpu_memory": torch.cuda.get_device_properties(0).total_memory if gpu else None,
        "versions": {
            n: version(n)
            for n in [
                "torch",
                "transformers",
                "sentence-transformers",
                "faiss-cpu",
                "rank-bm25",
                "numpy",
                "pandas",
                "pymupdf",
                "pydantic",
            ]
        },
        "cache": str(P["model_cache"].relative_to(ROOT)),
        "free_disk": shutil.disk_usage(ROOT).free,
    }
