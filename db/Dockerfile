FROM  arm64v8/mysql
COPY ./mysql-dump/ /docker-entrypoint-initdb.d/
RUN mkdir  /db_backups
COPY ./backup_db.sh .


