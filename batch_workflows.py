# batch_workflows.py
from __future__ import annotations

from datetime import timedelta
from temporalio import workflow
from temporalio.common import RetryPolicy

from batch_activities import submit_batch_job


@workflow.defn
class BatchJobWorkflow:
    @workflow.run
    async def run(
        self,
        s3_path: str,
        user_id: str,
        job_queue: str,
        job_definition: str,
        container_name: str,
        job_name_prefix: str,
        job_type: str,
    ) -> str:
        workflow.logger.info(f"Workflow started for input file: {s3_path}")

        batch_params = {
            "jobName": f"{job_name_prefix}-{workflow.info().workflow_id}",
            "jobQueue": job_queue,
            "jobDefinition": job_definition,
            "containerName": container_name,
            "command": [
                "--input-file",
                s3_path,
                "--user-id",
                user_id,
                "--job-type",
                job_type,
            ],
        }

        job_id = await workflow.execute_activity(
            submit_batch_job,
            batch_params,
            start_to_close_timeout=timedelta(minutes=30),
            retry_policy=RetryPolicy(maximum_attempts=3),
        )

        workflow.logger.info(f"Workflow completed. Final Batch Job ID: {job_id}")
        return f"Successfully submitted Batch Job: {job_id}"