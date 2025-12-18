# run_worker.py

import asyncio

from temporalio.client import Client
from temporalio.worker import Worker

from batch_activities import submit_batch_job
from batch_workflows import BatchJobWorkflow
from config import get_temporal_settings, require_non_empty


async def main():
    settings = get_temporal_settings()

    try:
        client = await Client.connect(
            settings.address,
            namespace=require_non_empty(settings.namespace, "TEMPORAL_NAMESPACE"),
            api_key=settings.api_key or None,
            tls=settings.use_tls,
        )
    except Exception as e:
        print(f"Error connecting to Temporal: {e}")
        exit(1)

    worker = Worker(
        client,
        task_queue=settings.task_queue,
        workflows=[BatchJobWorkflow],
        activities=[submit_batch_job],
    )

    print("Starting Temporal Worker...")
    print(
        f"Polling on Task Queue: '{settings.task_queue}' "
        f"in Namespace: '{settings.namespace}'"
    )
    print("Press Ctrl+C to shut down.")

    await worker.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nWorker shutting down gracefully.")