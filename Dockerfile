# Base image — Python 3.11 (stable version)
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Copy requirements file first (for better caching)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project files
COPY . .

# Create output directory
RUN mkdir -p output

# Expose port for external access (e.g., n8n)
EXPOSE 8000

# Start the server when the container runs
CMD ["python", "server.py"]