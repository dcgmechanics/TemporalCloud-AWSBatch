# Temporal → AWS Batch POC

A minimal, GitHub-ready example showing how a Temporal workflow can submit an AWS Batch job. The stack is intentionally small but production-shaped: configuration comes from environment variables, no secrets are committed, and scripts are CLI-driven.

## What’s here
- `batch_workflows.py`: Temporal workflow that prepares Batch parameters and executes the submit activity.
- `batch_activities.py`: Activity that submits the job to AWS Batch.
- `run_worker.py`: Starts the Temporal worker.
- `run_workflow.py`: Starts a workflow execution from the CLI.
- `print_message.py`: Simple Batch container entrypoint that logs the payload/args it receives.
- `Dockerfile`: Container for the Batch job command above.

## Prerequisites
- Python 3.9+ (matches the Dockerfile base image).
- Temporal Cloud namespace (or a self-hosted cluster).
- AWS account with Batch + SQS (if you use the queue helper).
- Credentials available to the scripts (via `AWS_PROFILE`, env vars, or instance role).

## Setup
1) Create a virtualenv and install deps:
```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2) Export environment variables (use your own values):
- `TEMPORAL_ADDRESS` – e.g. `us-east-1.aws.api.temporal.io:7233` or `localhost:7233`
- `TEMPORAL_NAMESPACE`
- `TEMPORAL_API_KEY` – only for Temporal Cloud; leave empty for local dev
- `TEMPORAL_TASK_QUEUE` – default `batch-job-task-queue`
- `TEMPORAL_USE_TLS` – `true`/`false` (default `true`)
- `BATCH_JOB_QUEUE` – ARN of your Batch job queue
- `BATCH_JOB_DEFINITION` – ARN (with revision) of your job definition
- `BATCH_CONTAINER_NAME` – container name defined in the job definition
- `BATCH_JOB_NAME_PREFIX` – default `temporal-batch-job`
- `BATCH_JOB_TYPE` – default `generic-job`
- `AWS_PROFILE` – optional; omit when using instance/role creds
- `AWS_REGION` – e.g. `us-east-1`

3) (Optional) keep secrets out of git: copy the variable list above into a local `.env` that you do **not** commit.

## Running it
Terminal 1 – start the worker:
```
python run_worker.py
```

Terminal 2 – start a workflow execution:
```
python run_workflow.py \
  --s3-path s3://your-bucket/path/file.csv \
  --user-id user-123 \
  --job-type demo
```
The workflow builds Batch parameters from environment variables and sends them to the activity. The activity submits the job and returns the AWS Batch `jobId`.

## AWS Batch container
- The included `Dockerfile` builds the simple demo image:
```
docker build -t batch-demo:latest .
```
- The workflow passes command overrides like:
```
--input-file <s3 path> --user-id <id> --job-type <type>
```
- Ensure your Batch job definition uses the same container name as `BATCH_CONTAINER_NAME`.

## Notes
- No secrets are checked in; everything is env-driven.
- Fail fast: missing required envs for Batch/Temporal raise clear errors before submission.
- Swap Temporal Cloud for local dev by pointing `TEMPORAL_ADDRESS`/`TEMPORAL_NAMESPACE` at your local cluster and leaving `TEMPORAL_API_KEY` empty.

## Visual walkthrough (screenshots)
- `AWS_BATCH_1.png` / `AWS_BATCH_2.png`: AWS Batch job details showing the job succeeded and the “essential container in task exited” status reason after completion.
- `AWS_ECS.png`: ECS task log stream from the Batch run, printing the full payload (`inputFile`, `userId`, `jobType`) and the simulated processing output.
- `Temporal_1.png` / `Temporal_2.png`: Temporal Cloud UI showing the workflow inputs (S3 path, user ID, Batch queue/definition/container/job type) and the result string with the returned AWS Batch job ID, plus the event history with the `submit_batch_job` activity execution.
- `Execution.png`: Local terminal run—left pane runs `run_worker.py` on the task queue; right pane runs `run_workflow.py` with sample args and prints the successful Batch job submission ID.

