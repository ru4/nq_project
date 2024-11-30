#!/bin/bash

# Current date in YYYY-MM-DD-HHMMSS format for unique backup filenames
DATE=$(date +%F-%H%M%S)
# Current date in YYYY-MM-DD format for daily and weekly backups
CURRENT_DATE=$(date +%F)
# Current week day (Mon, Tue, Wed...) for weekly backups
DAY_OF_WEEK=$(date +%a)
# Current month in YYYY-MM format for monthly backups
CURRENT_MONTH=$(date +%Y-%m)
# Current year for yearly backups
CURRENT_YEAR=$(date +%Y)

# Backup directory on the host
BACKUP_DIR="/db"
HOURLY_DIR="$BACKUP_DIR/hourly"
DAILY_DIR="$BACKUP_DIR/daily"
WEEKLY_DIR="$BACKUP_DIR/weekly"
MONTHLY_DIR="$BACKUP_DIR/monthly"
YEARLY_DIR="$BACKUP_DIR/yearly"

# Database credentials and details
DB_HOST="db"   # Name of the mysql container
DB_USER="root"
DB_PASSWORD="rbn543jklh"
DB_NAME="db"
NETWORK="nq_project_nq_net"   # Name of the network where mysql container is running

# Docker image version of MySQL
MYSQL_IMAGE="mysql:8.0"

# Backup filename
BACKUP_FILENAME="$BACKUP_DIR/$DB_NAME-$DATE.sql"

# Create necessary directories if they do not exist
mkdir -p $HOURLY_DIR $DAILY_DIR $WEEKLY_DIR $MONTHLY_DIR $YEARLY_DIR

# Run mysqldump within a new Docker container
docker run --rm --network $NETWORK $MYSQL_IMAGE \
  /usr/bin/mysqldump -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME > $BACKUP_FILENAME

# Compress the backup file
gzip $BACKUP_FILENAME

# Move the compressed backup file to the hourly directory
mv "$BACKUP_FILENAME.gz" "$HOURLY_DIR/$(basename $BACKUP_FILENAME)-$(date +%H%M%S).gz"

# Daily backup management
# Move today's backup to the daily folder and ensure only one backup per day
DAILY_BACKUP="$DAILY_DIR/db-$CURRENT_DATE.sql.gz"
if [ ! -f "$DAILY_BACKUP" ]; then
    mv "$HOURLY_DIR/$(basename $BACKUP_FILENAME)-$(date +%H%M%S).gz" "$DAILY_BACKUP"
fi

# Weekly backup management
# Move the current week's backup to the weekly folder and ensure one backup per week
WEEKLY_BACKUP="$WEEKLY_DIR/db-$CURRENT_DATE-$DAY_OF_WEEK.sql.gz"
if [ ! -f "$WEEKLY_BACKUP" ]; then
    mv "$DAILY_BACKUP" "$WEEKLY_BACKUP"
fi

# Monthly backup management
# Move this month's backup to the monthly folder and ensure one backup per month
MONTHLY_BACKUP="$MONTHLY_DIR/db-$CURRENT_DATE-$CURRENT_MONTH.sql.gz"
if [ ! -f "$MONTHLY_BACKUP" ]; then
    mv "$WEEKLY_BACKUP" "$MONTHLY_BACKUP"
else
    # Delete old backup if it exists, and then move the current backup
    rm "$MONTHLY_BACKUP"
    mv "$WEEKLY_BACKUP" "$MONTHLY_BACKUP"
fi

# Yearly backup management
# Move this year's backup to the yearly folder and ensure one backup per year
YEARLY_BACKUP="$YEARLY_DIR/db-$CURRENT_DATE-$CURRENT_YEAR.sql.gz"
if [ ! -f "$YEARLY_BACKUP" ]; then
    mv "$MONTHLY_BACKUP" "$YEARLY_BACKUP"
else
    # Delete old yearly backup if it exists, and then move the current backup
    rm "$YEARLY_BACKUP"
    mv "$MONTHLY_BACKUP" "$YEARLY_BACKUP"
fi

# Clean up old hourly backups (Keep only current day's backups in the hourly folder)
find "$HOURLY_DIR" -type f ! -name "*$CURRENT_DATE*" -exec rm -f {} \;
