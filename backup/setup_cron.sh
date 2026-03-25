#!/bin/bash

# --- Configuration ---
WORK_DIR="/home/ubuntu/nq_project"
DOCKER_BIN=$(which docker)
RCLONE_BIN=$(which rclone)
LOG_DIR="$WORK_DIR/backup/logs"

# Ensure log directory exists
mkdir -p "$LOG_DIR"

# --- Define Commands with Identifiable Tags ---

# 1. Media Backup to Cloud
TAG1="# BACKUP_MEDIA_CLOUD"
CMD1="$RCLONE_BIN copy --verbose --log-file=$LOG_DIR/rclone_media.log minio:media DigitalOceanSaber:saberbackup/media $TAG1"

# 2. Local DB Folder Sync to Cloud
TAG2="# BACKUP_DB_CLOUD"
CMD2="$RCLONE_BIN copy --verbose --log-file=$LOG_DIR/rclone_db.log $WORK_DIR/backup/db DigitalOceanSaber:saberbackup/db_backups $TAG2"

# 3. Create Local DB Backup (The Django Command)
TAG3="# GENERATE_DB_BACKUP"
CMD3="$DOCKER_BIN exec -i nq_web python manage.py backup_db >> $LOG_DIR/django_backup.log 2>&1 $TAG3"

# 4. Cloud Cleanup Script
TAG4="# CLOUD_CLEANUP"
CMD4="bash $WORK_DIR/backup/digital_ocean_saber_cleanup.sh >> $LOG_DIR/cleanup.log 2>&1 $TAG4"

# --- Update Crontab ---

# Function to safely update/add a cron line based on its tag
update_cron() {
    local schedule="$1"
    local cmd="$2"
    local tag="$3"
    
    # Remove any existing line with this tag and add the new one
    (crontab -l 2>/dev/null | grep -v "$tag"; echo "$schedule $cmd") | crontab -
}

echo "Updating crontab tasks..."

# Schedule the tasks
update_cron "20 * * * *" "$CMD1" "$TAG1"
update_cron "40 * * * *" "$CMD2" "$TAG2"
update_cron "0 * * * *"  "$CMD3" "$TAG3"
update_cron "0 0 * * *"  "$CMD4" "$TAG4"

echo "✅ All cron jobs updated successfully."
crontab -l | grep "#" # Show the newly added tagged lines