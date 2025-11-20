FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install virtualenv
RUN pip install --no-cache-dir virtualenv

# Create virtual environment
RUN virtualenv /opt/venv

# Activate virtual environment by modifying PATH
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements first for better caching
COPY requirements.txt .

# Install dependencies in virtual environment
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Copy tests directory
COPY tests/ tests/

# Expose Prometheus metrics port
EXPOSE 8000

# Run the application
CMD ["python", "app.py"]
