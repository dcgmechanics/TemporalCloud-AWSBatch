# Use a lightweight Python image
FROM python:3.9-slim

# Set the working directory
WORKDIR /app

# Copy the script into the container
COPY print_message.py .

# Define the entrypoint
ENTRYPOINT ["python", "print_message.py"]