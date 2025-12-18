# batch_activities.py
import asyncio
from temporalio import activity

from config import get_aws_settings

@activity.defn
async def submit_batch_job(params: dict) -> str:
    """Submits a job to AWS Batch and returns the jobId."""
    activity.logger.info(f"Submitting Batch job with parameters: {params}")
    
    try:
        import boto3  # Lazy import to keep workflow sandbox deterministic

        aws_settings = get_aws_settings()
        session = boto3.Session(
            profile_name=aws_settings.profile_name,
            region_name=aws_settings.region_name,
        )
        batch_client = session.client("batch")

        response = batch_client.submit_job(
            jobName=params["jobName"],
            jobQueue=params["jobQueue"],
            jobDefinition=params["jobDefinition"],
            # Use EcsPropertiesOverride instead of containerOverrides
            ecsPropertiesOverride={
                'taskProperties': [
                    {
                        'containers': [
                            {
                                # This name should match the container name in your Job Definition
                                'name': params.get("containerName", "batch-container"),
                                'command': params['command']
                            }
                        ]
                    }
                ]
            }
        )
        
        job_id = response['jobId']
        activity.logger.info(f"Successfully submitted job. Job ID: {job_id}")
        return job_id
        
    except Exception as e:
        activity.logger.error(f"Failed to submit job to AWS Batch: {e}")
        # Propagate the error to the workflow
        raise