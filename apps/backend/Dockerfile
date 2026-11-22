# Base image
FROM python:3.14

# Send stdout/stderr straight to terminal w/o buffering
ENV PYTHONUNBUFFERED=1

# NOTE: Build context is from the repo root
WORKDIR /apps

# Copy dependencies
COPY apps/backend/requirements.txt /apps/backend/requirements.txt

# Install dependencies before copying code
# These will only be reinstalled if requirements change
RUN pip install --no-cache-dir --upgrade -r /apps/backend/requirements.txt

# Copy code 
COPY apps/backend/src/shoe_recommender /apps/backend/src/shoe_recommender

# Run the app
WORKDIR /apps/backend/src/shoe_recommender
CMD ["fastapi", "run", "main.py", "--port", "8000"]