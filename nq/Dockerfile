###########
# BUILDER #
###########

# Pull official base image
FROM python:3.10-slim as builder

# Set work directory
RUN mkdir /svc
WORKDIR /svc

# Copy dependencies
COPY requirements.txt .

# Install build dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libssl-dev \
    libffi-dev \
    libjpeg-dev \
    zlib1g-dev \
    gettext \
    libmariadb-dev \
    git \
    && pip wheel -r requirements.txt --wheel-dir=/svc/wheels \
    && apt-get remove -y build-essential \
    && apt-get autoremove -y \
    && apt-get clean

#########
# FINAL #
#########

# Pull official base image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libjpeg-dev \
    zlib1g-dev \
    gettext \
    libmariadb-dev \
    mariadb-client \
    git \
    curl \
    && apt-get clean

# Copy files from the builder stage
COPY --from=builder /svc /svc

# Set work directory
WORKDIR /svc

# Install Python dependencies
RUN pip install --no-index --find-links=/svc/wheels -r requirements.txt

##################
# Set up application user and directories

# Create directory for the app user
RUN mkdir -p /home/nq

# Create the app group and user with explicit ID 1000 without a home directory
RUN groupadd -g 1001 nq && \
    useradd -u 1001 -g nq -M -s /bin/bash nq

# Set home directory
ENV HOME=/home/nq

# Create the appropriate directories

RUN mkdir -p $HOME/media/clients \
    && mkdir -p $HOME/media/passports \
    && mkdir -p $HOME/media/attachment \
    && mkdir -p $HOME/static\
    && mkdir -p $HOME/minio_data/media

RUN chown -R nq:nq $HOME/media
RUN chmod -R u+rwX $HOME/media

# Set work directory
WORKDIR $HOME

# Copy entrypoint script
COPY ./entrypoint.sh $HOME

# Set permissions
RUN chmod +x $HOME/entrypoint.sh

# Copy project
COPY . $HOME

# Change ownership of the home directory and its contents
RUN chown -R nq:nq $HOME

# Change to the app user
USER nq

# Set entrypoint
ENTRYPOINT ["bash", "/home/nq/entrypoint.sh"]
