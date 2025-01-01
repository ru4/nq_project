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
DB_HOST="db" # Name of the MySQL container
DB_USER="root"
DB_PASSWORD="$MYSQL_ROOT_PASSWORD"  # Use the sourced password
DB_NAME="$MYSQL_DATABASE"
NETWORK="nq_project_nq_net" # Docker network name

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

# Function to retain the latest N files in a directory
retain_latest_files() {
    TARGET_DIR="$1"
    RETAIN_COUNT="$2"
    
    # Get all files in the TARGET_DIR sorted by modification time
    FILES=($(find "$TARGET_DIR" -type f -name '*.sql.gz' | sort))
    if [[ ${#FILES[@]} -gt $RETAIN_COUNT ]]; then
        FILES_TO_DELETE=("${FILES[@]:0:${#FILES[@]}-$RETAIN_COUNT}")
        for file in "${FILES_TO_DELETE[@]}"; do
            if [[ -f "$file" ]]; then
                rm "$file"
                echo "Deleted $file"
            fi
        done
    fi
}

# Function to process files from SRC_DIR to DEST_DIR
process_folder() {
    SRC_DIR="$1"
    DEST_DIR="$2"
    CONDITION="$3"
    NAME_FORMAT="$4"

    # Get all files in the SRC_DIR
    ALL_FILES=($(find "$SRC_DIR" -type f -name '*.sql.gz' | sort))

    # Filter files based on the condition
    for file in "${ALL_FILES[@]}"; do
        FILENAME=$(basename "$file")
        # Extract the date (YYYY-MM-DD) from the filename format db-YYYY-MM-DD-DAY.sql.gz
        FILE_DATE=$(echo "$FILENAME" | grep -o '[0-9]\{4\}-[0-9]\{2\}-[0-9]\{2\}')
        
        echo "Processing file: $FILENAME | Extracted date: $FILE_DATE"
        
        if [ ! -z "$FILE_DATE" ] && eval "$CONDITION"; then
            DAY_OF_WEEK=$(date --date="$FILE_DATE" +%A)
            NEW_FILE="$DEST_DIR/$(printf "$NAME_FORMAT" "$FILE_DATE" "$DAY_OF_WEEK")"
            
            # Avoid duplicating files
            if [[ ! -f "$NEW_FILE" ]]; then
                cp "$file" "$NEW_FILE"
                echo "Copied $file to $NEW_FILE"
            else
                echo "File already exists: $NEW_FILE"
            fi
        fi
    done
}

# Process Hourly -> Daily (copy files to Daily)
process_folder "$HOURLY_DIR" "$DAILY_DIR" "true" "db-%s-%s.sql.gz"
retain_latest_files "$DAILY_DIR" 7 # Keep only the latest 7 files in Daily

# Process Daily -> Weekly (only files for Monday)
process_folder "$DAILY_DIR" "$WEEKLY_DIR" "[[ \$(date --date=\"\$FILE_DATE\" +%u) -eq 1 ]]" "db-%s-%s.sql.gz"
retain_latest_files "$WEEKLY_DIR" 4 # Keep only the latest 4 files in Weekly

# Process Daily -> Monthly (only files for the first day of the month)
process_folder "$DAILY_DIR" "$MONTHLY_DIR" "[[ \$(date --date=\"\$FILE_DATE\" +%d) -eq 01 ]]" "db-%s-%s.sql.gz"
retain_latest_files "$MONTHLY_DIR" 12 # Keep only the latest 12 files in Monthly

# Process Daily -> Yearly (only files for the first day of January)
process_folder "$DAILY_DIR" "$YEARLY_DIR" "[[ \$(date --date=\"\$FILE_DATE\" +%m-%d) == \"01-01\" ]]" "db-%s-%s.sql.gz"
retain_latest_files "$YEARLY_DIR" 10 # Keep only the latest 10 files in Yearly

# Retain only the latest 24 files in the Hourly directory
retain_latest_files "$HOURLY_DIR" 24