#!/bin/bash

# Backup rotation script for DigitalOcean Saber backup container
# Path to rclone configuration file
RCLONE_CONFIG="/home/ubuntu/.config/rclone/rclone.conf"

# Remote and paths
REMOTE="DigitalOceanSaber:saberbackup/db_backups"

# Rotation settings
HOURLY_KEEP=24
DAILY_KEEP=7
WEEKLY_KEEP=4
MONTHLY_KEEP=12

# Function to rotate backups
rotate_backups() {
    local folder=$1
    local keep_count=$2

    echo "Processing $folder backups: Keeping latest $keep_count files"
    
    # List files sorted by modification time (newest first)
    files=$(rclone --config="$RCLONE_CONFIG" lsf "$REMOTE/$folder/" | sort -r)
    
    # Count files
    total_files=$(echo "$files" | wc -l)
    
    if [[ $total_files -le $keep_count ]]; then
        echo "No files to delete in $folder. Total files: $total_files"
        return
    fi
    
    # Delete older files
    echo "$files" | tail -n +$((keep_count + 1)) | while read -r file; do
        full_path="$REMOTE/$folder/$file"
        rclone --config="$RCLONE_CONFIG" delete "$full_path"
        echo "Deleted: $full_path"
    done
}

# Rotate backups for each period
rotate_backups "Hourly" $HOURLY_KEEP
rotate_backups "Daily" $DAILY_KEEP
rotate_backups "Weekly" $WEEKLY_KEEP
rotate_backups "Monthly" $MONTHLY_KEEP

echo "Backup rotation complete."