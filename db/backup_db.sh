#!/bin/bash

# Set the backup folder
BACKUP_FOLDER=/db_backups

# Set the database credentials from environment variables
DB_USER=${MYSQL_USER}
DB_PASSWORD=${MYSQL_PASSWORD}
DB_NAME=${MYSQL_DATABASE}

# Set the filename with the current date
FILENAME="db_backup_$(date +\%Y-\%m-\%d).sql.gz"

# Dump the database and compress it
mysqldump -u $DB_USER -p$DB_PASSWORD $DB_NAME | gzip > $BACKUP_FOLDER/$FILENAME