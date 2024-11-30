#!/bin/bash

# Current date in YYYY-MM-DD-HHMMSS format for unique backup filenames
DATE=$(date +%F-%H%M%S)

# Get the current date, hour, day, week, month, and year for categorization
YEAR=$(date +%Y)
MONTH=$(date +%m)
DAY=$(date +%d)
WEEK=$(date +%V)  # Week number in the year
HOUR=$(date +%H)

# Backup base directory on the host
BACKUP_DIR="db"

# Database credentials and details
DB_HOST="db" # Name of the MySQL container
DB_USER="root"
DB_PASSWORD="rbn543jklh"
DB_NAME="db"
NETWORK="nq_project_nq_net" # Name of the network where MySQL container is running.

# Docker image version of MySQL
MYSQL_IMAGE="mysql:8.0"

# Backup filename
BACKUP_FILENAME="$BACKUP_DIR/$DB_NAME-$DATE.sql"

# Run mysqldump within a new Docker container
docker run --rm --network $NETWORK $MYSQL_IMAGE \
  /usr/bin/mysqldump -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME > $BACKUP_FILENAME

# Compress the backup file
gzip $BACKUP_FILENAME

# Define directories for different backup types
HOURLY_DIR="$BACKUP_DIR/hourly"
DAILY_DIR="$BACKUP_DIR/daily"
WEEKLY_DIR="$BACKUP_DIR/weekly"
MONTHLY_DIR="$BACKUP_DIR/monthly"
YEARLY_DIR="$BACKUP_DIR/yearly"

# Create directories if they don't exist
mkdir -p $HOURLY_DIR $DAILY_DIR $WEEKLY_DIR $MONTHLY_DIR $YEARLY_DIR

# Move the backup file to the hourly folder
mv "$BACKUP_FILENAME.gz" "$HOURLY_DIR/$DB_NAME-$DATE.sql.gz"

# Cleanup old hourly backups (older than 1 hour)
find $HOURLY_DIR -type f -mmin +60 -exec rm -f {} \;

# Move the backup file to the daily folder (one backup per day of the week)
DAILY_BACKUP_FILENAME="$DAILY_DIR/$DB_NAME-$YEAR-$MONTH-$DAY.sql.gz"
mv "$HOURLY_DIR/$DB_NAME-$DATE.sql.gz" "$DAILY_BACKUP_FILENAME"

# Cleanup old daily backups (older than 1 day)
find $DAILY_DIR -type f -mtime +1 -exec rm -f {} \;

# Move the backup file to the weekly folder (one backup per week of the month)
WEEKLY_BACKUP_FILENAME="$WEEKLY_DIR/$DB_NAME-$YEAR-$MONTH-WEEK$WEEK.sql.gz"
mv "$DAILY_BACKUP_FILENAME" "$WEEKLY_BACKUP_FILENAME"

# Cleanup old weekly backups (older than 1 week)
find $WEEKLY_DIR -type f -mtime +7 -exec rm -f {} \;

# Move the backup file to the monthly folder (one backup per month of the year)
MONTHLY_BACKUP_FILENAME="$MONTHLY_DIR/$DB_NAME-$YEAR-$MONTH.sql.gz"
mv "$WEEKLY_BACKUP_FILENAME" "$MONTHLY_BACKUP_FILENAME"

# Cleanup old monthly backups (older than 1 month)
find $MONTHLY_DIR -type f -mtime +30 -exec rm -f {} \;

# Move the backup file to the yearly folder (one backup per year)
YEARLY_BACKUP_FILENAME="$YEARLY_DIR/$DB_NAME-$YEAR.sql.gz"
mv "$MONTHLY_BACKUP_FILENAME" "$YEARLY_BACKUP_FILENAME"

# Cleanup old yearly backups (older than 1 year)
find $YEARLY_DIR -type f -mtime +365 -exec rm -f {} \;

echo "Backup completed and moved to appropriate directories."
