# run_workflow.py
import argparse
import asyncio
import time

from temporalio.client import Client

from batch_workflows import BatchJobWorkflow
from config import get_batch_settings, get_temporal_settings, require_non_empty


async def main(args: argparse.Namespace) -> None:
    settings = get_temporal_settings()
    batch_settings = get_batch_settings()

    client = await Client.connect(
        settings.address,
        namespace=require_non_empty(settings.namespace, "TEMPORAL_NAMESPACE"),
        api_key=settings.api_key or None,
        tls=settings.use_tls,
    )

    job_type = args.job_type or batch_settings.default_job_type
    workflow_id = args.workflow_id or f"{settings.task_queue}-{args.user_id}-{int(time.time())}"

    print("Executing workflow...")
    result = await client.execute_workflow(
        BatchJobWorkflow.run,
        args=[
            args.s3_path,
            args.user_id,
            require_non_empty(batch_settings.job_queue, "BATCH_JOB_QUEUE"),
            require_non_empty(batch_settings.job_definition, "BATCH_JOB_DEFINITION"),
            batch_settings.container_name,
            batch_settings.job_name_prefix,
            job_type,
        ],
        id=workflow_id,
        task_queue=settings.task_queue,
    )

    print(f"Workflow finished. Result: {result}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Start a Temporal workflow that submits an AWS Batch job.")
    parser.add_argument("--s3-path", required=True, help="S3 URI for the input file.")
    parser.add_argument("--user-id", required=True, help="User identifier for the job.")
    parser.add_argument(
        "--job-type",
        help="Optional job type; falls back to BATCH_JOB_TYPE if omitted.",
    )
    parser.add_argument(
        "--workflow-id",
        help="Optional workflow ID. If omitted a unique one is generated.",
    )

    parsed_args = parser.parse_args()
    asyncio.run(main(parsed_args))