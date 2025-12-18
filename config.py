from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Load values from a local .env file when present (safe no-op in prod)
load_dotenv()


@dataclass
class TemporalSettings:
    address: str
    namespace: str
    api_key: str
    task_queue: str
    use_tls: bool


@dataclass
class BatchSettings:
    job_queue: str
    job_definition: str
    container_name: str
    job_name_prefix: str
    default_job_type: str


@dataclass
class AwsSettings:
    profile_name: str | None
    region_name: str | None


def get_temporal_settings() -> TemporalSettings:
    tls_raw = os.getenv("TEMPORAL_USE_TLS", "true").lower()
    use_tls = tls_raw not in ("false", "0", "no")

    return TemporalSettings(
        address=os.getenv("TEMPORAL_ADDRESS", "localhost:7233"),
        namespace=os.getenv("TEMPORAL_NAMESPACE", "default"),
        api_key=os.getenv("TEMPORAL_API_KEY", ""),
        task_queue=os.getenv("TEMPORAL_TASK_QUEUE", "batch-job-task-queue"),
        use_tls=use_tls,
    )


def get_batch_settings() -> BatchSettings:
    return BatchSettings(
        job_queue=os.getenv("BATCH_JOB_QUEUE", ""),
        job_definition=os.getenv("BATCH_JOB_DEFINITION", ""),
        container_name=os.getenv("BATCH_CONTAINER_NAME", "batch-container"),
        job_name_prefix=os.getenv("BATCH_JOB_NAME_PREFIX", "temporal-batch-job"),
        default_job_type=os.getenv("BATCH_JOB_TYPE", "generic-job"),
    )


def get_aws_settings() -> AwsSettings:
    profile_name = os.getenv("AWS_PROFILE")
    return AwsSettings(
        profile_name=profile_name if profile_name else None,
        region_name=os.getenv("AWS_REGION"),
    )


def require_non_empty(value: str, env_name: str) -> str:
    if not value:
        raise ValueError(
            f"Missing required configuration '{env_name}'. "
            f"Set it in your environment or .env file."
        )
    return value

