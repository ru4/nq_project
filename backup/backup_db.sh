#!/bin/bash

# Current date in YYYY-MM-DD-HHMMSS format for unique backup filenames
DATE=$(date +%F-%H%M%S)

# Backup directory on the host
BACKUP_DIR="db"

# Subdirectories for retention categories
DAILY_DIR="$BACKUP_DIR/daily"
WEEKLY_DIR="$BACKUP_DIR/weekly"
MONTHLY_DIR="$BACKUP_DIR/monthly"
YEARLY_DIR="$BACKUP_DIR/yearly"

# Create retention directories if they don't exist
mkdir -p "$DAILY_DIR" "$WEEKLY_DIR" "$MONTHLY_DIR" "$YEARLY_DIR"

# Database credentials and details
DB_HOST="db" #name of the mysql container
DB_USER="root"
DB_PASSWORD="rbn543jklh"
DB_NAME="db"
NETWORK="nq_project_nq_net"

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

# Process existing backup files
for file in $BACKUP_DIR/*.sql.gz; do
  # Extract the date from the filename
  FILE_DATE=$(basename "$file" | awk -F'-' '{print $2"-"$3"-"$4}')
  
  if [[ $FILE_DATE == $CURRENT_DATE ]]; then
    # Move all current-day backups to the daily directory
    mv "$file" "$DAILY_DIR/"
  elif [[ $FILE_DATE == $PREVIOUS_DAY ]]; then
    # Move one backup for the previous day to the daily directory
    mv "$file" "$DAILY_DIR/"
  elif [[ $FILE_DATE == $PREVIOUS_WEEK ]]; then
    # Move one backup for the previous week to the weekly directory
    mv "$file" "$WEEKLY_DIR/"
  elif [[ $FILE_DATE == $PREVIOUS_MONTH ]]; then
    # Move one backup for the previous month to the monthly directory
    mv "$file" "$MONTHLY_DIR/"
  elif [[ $FILE_DATE == $PREVIOUS_YEAR ]]; then
    # Move one backup for the previous year to the yearly directory
    mv "$file" "$YEARLY_DIR/"
  else
    # Delete all other files
    rm -f "$file"
  fi
done
