# Use a lightweight Python image
FROM python:3.12 AS base

# Set environment variables to improve performance
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Update OS and install required dependencies
RUN apt-get update && apt-get install -yyq build-essential libffi-dev fonts-indic xvfb

# Install GDAL and PROJ for PostGIS support
RUN apt-get update && apt-get install -y \
    gdal-bin \
    libgdal-dev \
    libproj-dev \
    && rm -rf /var/lib/apt/lists/*

#  Set GDAL library path
ENV GDAL_LIBRARY_PATH=/usr/lib/libgdal.so

# Upgrade pip
RUN pip install --upgrade pip

# Set the working directory inside the container
WORKDIR /cma

# Copy requirements and install dependencies
COPY ./requirements.txt requirements.txt
RUN pip install -r requirements.txt

# Install Gunicorn explicitly (optional if it's in requirements.txt)
RUN pip install gunicorn  

# Copy the rest of the project files
COPY . .

# Create a non-root user for security
RUN adduser --disabled-login user
USER user

# Expose the Django app's port
EXPOSE 8000

# Start the server using Gunicorn
CMD ["gunicorn", "--bind", ":8000", "--workers", "3", "--timeout", "300", "cma_communities.wsgi"]