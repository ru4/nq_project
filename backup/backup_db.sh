#!/bin/bash

# Source the environment file
source ../.env

# Current date in YYYY-MM-DD-HHMMSS format for unique backup filenames
DATE=$(date +%F-%H%M%S)

# Backup directory on the host
BACKUP_DIR="db"

HOURLY_DIR="$BACKUP_DIR/Hourly"
DAILY_DIR="$BACKUP_DIR/Daily"
WEEKLY_DIR="$BACKUP_DIR/Weekly"
MONTHLY_DIR="$BACKUP_DIR/Monthly"
YEARLY_DIR="$BACKUP_DIR/Yearly"

# Database credentials and details
DB_HOST="db" #"$MYSQL_ROOT_HOST" # Name of the MySQL container
DB_USER="root"
DB_PASSWORD="$MYSQL_ROOT_PASSWORD"  # Use the sourced password
DB_NAME="$MYSQL_DATABASE"
NETWORK="nq_project_nq_net" # "$NETWORK" Docker network name

# Docker image version of MySQL
MYSQL_IMAGE="mysql:8.0"

# Create directories if they don't exist
mkdir -p "$HOURLY_DIR" "$DAILY_DIR" "$WEEKLY_DIR" "$MONTHLY_DIR" "$YEARLY_DIR"

# Backup filename
BACKUP_FILENAME="$HOURLY_DIR/$DB_NAME-$DATE.sql"

# Run mysqldump within a new Docker container
docker run --rm --network $NETWORK $MYSQL_IMAGE \
  sh -c "exec /usr/bin/mysqldump -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME" > $BACKUP_FILENAME

# Compress the backup file
gzip $BACKUP_FILENAME

# Get today's date and the current week, month, and year
TODAY=$(date +%Y-%m-%d)
WEEK_AGO=$(date --date="7 days ago" +%Y-%m-%d)
MONTH_AGO=$(date --date="1 month ago" +%Y-%m)
YEAR_AGO=$(date --date="1 year ago" +%Y)

# Function to process a folder
process_folder() {
    SRC_DIR="$1"
    DEST_DIR="$2"
    AGE_LIMIT="$3"
    NAME_FORMAT="$4"
    RETAIN_COUNT="$5"

    # Get all files in the folder, sorted by modification time (newest last)
    ALL_FILES=($(find "$SRC_DIR" -type f -name '*.sql.gz' | sort))

    # If there are files, process them
    if [[ ${#ALL_FILES[@]} -gt 0 ]]; then
        # Move the oldest file older than AGE_LIMIT to DEST_DIR
        OLD_FILES=()
        for file in "${ALL_FILES[@]}"; do
            # Extract the date from the filename (format db-YYYY-MM-DD-HHMMSS.sql.gz)
            FILENAME=$(basename "$file")
            FILE_DATE=$(echo "$FILENAME" | cut -d'-' -f2-4)  # Extract YYYY-MM-DD
            FILE_TIMESTAMP=$(date -d "$FILE_DATE" +%s)
            AGE_TIMESTAMP=$(date -d "$AGE_LIMIT" +%s)

            # Compare timestamps
            if [[ "$FILE_TIMESTAMP" -le "$AGE_TIMESTAMP" ]]; then
                OLD_FILES+=("$file")
            fi
        done

        # If there are old files, move the oldest one
        if [[ ${#OLD_FILES[@]} -gt 0 ]]; then
            OLDEST_FILE="${OLD_FILES[0]}"
            FILE_DATE=$(basename "$OLDEST_FILE" | cut -d'-' -f2-4)
            DAY_OF_WEEK=$(date --date="$FILE_DATE" +%A)
            NEW_FILE="$DEST_DIR/$(printf "$NAME_FORMAT" "$FILE_DATE" "$DAY_OF_WEEK")"
            cp "$OLDEST_FILE" "$NEW_FILE"
            echo "Copied $OLDEST_FILE to $NEW_FILE"
        fi

        # Enforce RETAIN_COUNT: Keep only the most recent RETAIN_COUNT files
        if [[ ${#ALL_FILES[@]} -gt $RETAIN_COUNT ]]; then
            FILES_TO_DELETE=("${ALL_FILES[@]:0:${#ALL_FILES[@]}-$RETAIN_COUNT}")
            for file in "${FILES_TO_DELETE[@]}"; do
                if [[ -f "$file" ]]; then
                    rm "$file"
                    echo "Deleted $file"
                else
                    echo "File $file does not exist. Skipping."
                fi
            done
        fi
    fi
}

# Process Hourly -> Daily (delete everything but the latest 24 files in Hourly)
process_folder "$HOURLY_DIR" "$DAILY_DIR" "$TODAY" "db-%s-%s.sql.gz" 24

# Process Daily -> Weekly (delete everything but the latest 7 files in Daily)
process_folder "$DAILY_DIR" "$WEEKLY_DIR" "$WEEK_AGO" "db-%s-%s.sql.gz" 7

# Process Weekly -> Monthly (delete everything but the latest 4 files in Weekly)
process_folder "$WEEKLY_DIR" "$MONTHLY_DIR" "$MONTH_AGO-01" "db-%s-%s.sql.gz" 4

# Process Monthly -> Yearly (delete everything but the latest 12 files in Monthly)
process_folder "$MONTHLY_DIR" "$YEARLY_DIR" "$YEAR_AGO-01-01" "db-%s-%s.sql.gz" 12

echo "Backup organization completed."