import hashlib
import logging
import os
from typing import Literal

ModelVersion = Literal["v1", "v2"]


def select_model_version(
    client_id: str | None = None,
    force_version: ModelVersion | None = None,
) -> ModelVersion:
    if force_version in ("v1", "v2"):
        return force_version

    split_ratio = float(os.getenv("AB_SPLIT_RATIO", "0.5"))
    split_ratio = min(max(split_ratio, 0.0), 1.0)

    if client_id:
        bucket = int(hashlib.md5(client_id.encode()).hexdigest(), 16) % 100
    else:
        import random

        bucket = random.randint(0, 99)

    return "v2" if bucket < split_ratio * 100 else "v1"
