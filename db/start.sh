#!/bin/sh
crond &
# Start the MySQL server in the background

printenv > /etc/environment
mysqld

# Start the cron daemon in the foreground
#when first creating the container i have to comment this file