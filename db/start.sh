#!/bin/sh
crond &
# Start the MySQL server in the background
mysqld

# Start the cron daemon in the foreground
