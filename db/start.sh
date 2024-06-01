#!/bin/sh
crond &
# Start the MySQL server in the background

printenv > /etc/environment
mysqld

# Start the cron daemon in the foreground
