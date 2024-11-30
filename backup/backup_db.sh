#!/bin/bash

# Current date in YYYY-MM-DD-HHMMSS format for unique backup filenames
DATE=$(date +%F-%H%M%S)

# Backup directory on the host
BACKUP_DIR="db"

# Database credentials and details
DB_HOST="db" #name of the mysql container
DB_USER="root"
DB_PASSWORD="rbn543jklh"
DB_NAME="db"
NETWORK="nq_project_nq_net" #name of the network where mysql container is running

# Docker image version of MySQL
MYSQL_IMAGE="mysql:8.0"

# Backup filename
BACKUP_FILENAME="$BACKUP_DIR/$DB_NAME-$DATE.sql"

# Run mysqldump within a new Docker container
docker run --rm --network $NETWORK $MYSQL_IMAGE \
  /usr/bin/mysqldump -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME > $BACKUP_FILENAME

# Compress the backup file
gzip $BACKUP_FILENAME

# Retention policy logic
# Get current and required dates
CURRENT_DATE=$(date +%F)
PREVIOUS_DAY=$(date -d "yesterday" +%F)
PREVIOUS_WEEK=$(date -d "last week" +%F)
PREVIOUS_MONTH=$(date -d "last month" +%F)
PREVIOUS_YEAR=$(date -d "last year" +%F)

# Loop through backup files and apply the retention policy
for file in $BACKUP_DIR/*.sql.gz; do
  # Extract the date from the filename
  FILE_DATE=$(basename "$file" | awk -F'-' '{print $2"-"$3"-"$4}')
  
  if [[ $FILE_DATE == $CURRENT_DATE ]]; then
    # Keep all files for the current day
    continue
  elif [[ $FILE_DATE == $PREVIOUS_DAY ]] || \
       [[ $FILE_DATE == $PREVIOUS_WEEK ]] || \
       [[ $FILE_DATE == $PREVIOUS_MONTH ]] || \
       [[ $FILE_DATE == $PREVIOUS_YEAR ]]; then
    # Keep one file for previous day/week/month/year
    continue
  else
    # Delete all other files
    rm -f "$file"
  fi
done
