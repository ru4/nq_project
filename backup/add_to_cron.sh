#!/bin/bash

# Set the work directory
WORK_DIR="/home/ubuntu/nq_project"

# Backup media files
COMMAND1="rclone copy --verbose --log-file=$WORK_DIR/backup/logs/rclone.log $WORK_DIR/nq/media DigitalOceanSaber:saberbackup/media"

# Backup DB files
COMMAND2="rclone copy --verbose --log-file=$WORK_DIR/backup/logs/rclone.log $WORK_DIR/backup/db DigitalOceanSaber:saberbackup/db_backups" 

# Create DB backup files and remove old files locally
COMMAND3="cd $WORK_DIR/backup && ./backup_db.sh"

# Cleanup old files in the cloud
COMMAND4="cd $WORK_DIR/backup && ./digital_ocean_saber_cleanup.sh"

# Check if the command already exists in cron
if ! crontab -l | grep -q "$COMMAND1"; then
  # Add the command to cron if it doesn't exist
  crontab -l | { cat; echo "20 * * * * $COMMAND1"; } | crontab -
fi

if ! crontab -l | grep -q "$COMMAND2"; then
  crontab -l | { cat; echo "40 * * * * $COMMAND2"; } | crontab -
fi

if ! crontab -l | grep -q "$COMMAND3"; then
  crontab -l | { cat; echo "0 * * * * $COMMAND3"; } | crontab -
fi

if ! crontab -l | grep -q "$COMMAND4"; then
  crontab -l | { cat; echo "0 0 * * * $COMMAND4"; } | crontab -
fi
