# Use Python 3.11 as the base image
FROM tiangolo/uvicorn-gunicorn-fastapi:python3.11

# Set working directory
WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY requirements.txt /app/requirements.txt

# Install dependencies
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy config file first to ensure it's available
COPY config.py /app/config.py

# Copy all remaining code
COPY . /app

# Set environment variables for app discovery and configuration
ENV MODULE_NAME=afra_server
ENV VARIABLE_NAME=app
ENV PYTHONPATH=/app

# Expose the port the app runs on
EXPOSE 8000

# Command to run the application
CMD ["python", "afra_server.py"] 