import argparse
import json
import time


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Demo AWS Batch task that prints its inputs.")
    parser.add_argument(
        "--payload",
        type=str,
        help="Optional JSON payload. If provided, overrides other flags.",
    )
    parser.add_argument("--input-file", dest="input_file", help="S3 input file path.")
    parser.add_argument("--user-id", dest="user_id", help="User identifier.")
    parser.add_argument("--job-type", dest="job_type", help="Job type/name.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    print("=========================================")
    print("      AWS BATCH JOB STARTED (POC)        ")
    print("=========================================")

    try:
        if args.payload:
            processing_data = json.loads(args.payload)
        else:
            processing_data = {
                "inputFile": args.input_file,
                "userId": args.user_id,
                "jobType": args.job_type,
            }

        print("\n--- FULL PAYLOAD DUMP ---")
        print(json.dumps(processing_data, indent=4))
        print("-------------------------")

    except json.JSONDecodeError as e:
        print(f"ERROR: Failed to decode JSON payload: {e}")
        print(f"Raw input was: {args.payload}")
        exit(1)

    print("Simulating processing...")
    time.sleep(5)
    print("Work complete.")
    print("=========================================")