#!/bin/bash

# Set the work directory
WORK_DIR="/home/ubuntu/nq_project"

# Set the command to add to cron
# COMMAND="cd $WORK_DIR && docker compose up -d rclone0 rclone1"

#backup media files
COMMAN1="rclone copy --verbose --log-file=/home/ubuntu/nq_project/backup/logs/rclone.log /home/ubuntu/nq_project/nq/media DigitalOceanSaber:saberbackup/media"

#backup db files
COMMAND2="rclone copy --verbose --log-file=/home/ubuntu/nq_project/backup/logs/rclone.log /home/ubuntu/nq_project/backup/db DigitalOceanSaber:saberbackup/db_backups" 

#create db backup files and remove old files in local
COMMAND3="cd /home/ubuntu/nq_project/backup && ./backup_db.sh"

#cleanup old files in cloud
COMMAND4="cd /home/ubuntu/nq_project/backup && ./digital_ocean_saber_cleanup.sh"

# Check if the command already exists in cron
if ! crontab -l | grep -q "$COMMAND1"; then
  # Add the command to cron if it doesn't exist
  crontab -l | { cat; echo "20 * * * * $COMMAND"; } | crontab -
fi

# Check if the command already exists in cron
if ! crontab -l | grep -q "$COMMAND2"; then
  # Add the command to cron if it doesn't exist
  crontab -l | { cat; echo "60 * * * * $COMMAND2"; } | crontab -
fi

# Check if the command already exists in cron
if ! crontab -l | grep -q "$COMMAND3"; then
  # Add the command to cron if it doesn't exist
  crontab -l | { cat; echo "0 * * * * $COMMAND3"; } | crontab -
fi

# Check if the command already exists in cron
if ! crontab -l | grep -q "$COMMAND4"; then
  # Add the command to cron if it doesn't exist
  crontab -l | { cat; echo "0 0 * * * $COMMAND4"; } | crontab -
fi