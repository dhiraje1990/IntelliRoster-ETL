# Use the official Python 3.13 slim image
FROM python:3.13-slim

# Install Java (Required for Apache Spark) and other utilities
RUN apt-get update && \
    apt-get install -y default-jre curl && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Set JAVA_HOME environment variable for Spark
ENV JAVA_HOME=/usr/lib/jvm/default-java

# Set the working directory inside the container
WORKDIR /app

# Copy dependencies and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Expose port 8888 if you want to use JupyterLab for prototyping
EXPOSE 8888

# By default, start JupyterLab so you can prototype interactively
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root"]
