#!/bin/bash

source /etc/environment

# Set the backup folder
BACKUP_FOLDER=/db_backups

# Set the database credentials from environment variables
DB_USER=root
DB_PASSWORD=${MYSQL_PASSWORD}
DB_NAME=${MYSQL_DATABASE}

# Ensure environment variables are set (optional)
: "${MYSQL_PASSWORD:?Environment variable MYSQL_PASSWORD is required}"
: "${MYSQL_DATABASE:?Environment variable MYSQL_DATABASE is required}"

# Set the filename with the current date
FILENAME="db_backup_$(date +\%Y-\%m-\%d).sql.gz"

# Log file for debugging
LOG_FILE="/var/log/db_backup.log"

# Dump the database and compress it, log output and errors
/usr/bin/mysqldump -u $DB_USER -p$DB_PASSWORD $DB_NAME 2>> $LOG_FILE | /bin/gzip > $BACKUP_FOLDER/$FILENAME 2>> $LOG_FILE

if [ $? -eq 0 ]; then
  echo "$(date +\%Y-\%m-\%d\ %H:%M:%S) - Backup successful: $FILENAME" >> $LOG_FILE
else
  echo "$(date +\%Y-\%m-\%d\ %H:%M:%S) - Backup failed" >> $LOG_FILE
fi