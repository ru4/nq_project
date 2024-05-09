#!/bin/bash

# Set the work directory
WORK_DIR="/home/ubuntu/nq_project"

# Set the command to add to cron
COMMAND="cd $WORK_DIR && docker compose up -d db_backup rclone0 rclone1"

# Check if the command already exists in cron
if ! crontab -l | grep -q "$COMMAND"; then
  # Add the command to cron if it doesn't exist
  crontab -l | { cat; echo "0 0 * * * $COMMAND"; } | crontab -
fi