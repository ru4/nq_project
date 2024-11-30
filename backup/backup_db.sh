#!/bin/bash

# Current date in YYYY-MM-DD-HHMMSS format for unique backup filenames
DATE=$(date +%F-%H%M%S)

# Backup directory on the host
BACKUP_DIR="db"

# Database credentials and details
DB_HOST="db" # name of the mysql container
DB_USER="root"
DB_PASSWORD="rbn543jklh"
DB_NAME="db"
NETWORK="nq_project_nq_net" # name of the network where mysql container is running. You can check the list of the docker networks using docker network ls

# Docker image version of MySQL
MYSQL_IMAGE="mysql:8.0"

# Backup filename
BACKUP_FILENAME="$BACKUP_DIR/$DB_NAME-$DATE.sql"

# Run mysqldump within a new Docker container
docker run --rm --network $NETWORK $MYSQL_IMAGE \
  sh -c "exec /usr/bin/mysqldump -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME" > $BACKUP_FILENAME

# Compress the backup file
gzip $BACKUP_FILENAME
