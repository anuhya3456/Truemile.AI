# Use Python 3.11 Alpine for smaller image size
FROM python:3.11-alpine

# Set working directory
WORKDIR /app

# Create logs directory
RUN mkdir -p logs

# Install system dependencies
RUN apk add --no-cache gcc g++ postgresql-dev

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user for security
RUN addgroup -g 1001 -S truemile && \
    adduser -S truemile -u 1001

# Change ownership of app directory
RUN chown -R truemile:truemile /app

# Switch to non-root user
USER truemile

# Expose ports
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Start the application
CMD ["python", "run.py"]
