FROM  arm64v8/mysql
COPY ./mysql-dump/ /docker-entrypoint-initdb.d/
RUN mkdir  /db_backups
COPY ./backup_db.sh .

# # Install cron
# # Install cron using dnf
# RUN microdnf update -y && microdnf install -y cronie
# # Ensure /etc/cron.d directory exists
# RUN mkdir -p /etc/cron.d

# RUN echo "0 0 * * * /backup_db.sh >> /var/log/cron.log 2>&1" > /etc/cron.d/backup_db


# # Apply cron job
# RUN crontab /etc/cron.d/backup_db

# # Create the log file to be able to run tail
# RUN touch /var/log/cron.log

# # Ensure the entrypoint script is executable
# RUN chmod +x /backup_db.sh


# # Add a script to run both MySQL and crond
# COPY start.sh /start.sh
# RUN chmod +x /start.sh

# ENTRYPOINT ["/start.sh"]