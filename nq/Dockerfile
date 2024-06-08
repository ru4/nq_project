###########
# BUILDER #
###########

# pull official base image
# FROM contraslash/alpine-pillow as builder
FROM python:3.10.5-alpine3.16 as base

# set work directory
RUN mkdir /svc
WORKDIR /svc
COPY requirements.txt .

RUN rm -rf /var/cache/apk/* && \
    rm -rf /tmp/*

# set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1


RUN apk update

# install pillow support

RUN apk add --update  libressl-dev libffi-dev git\
	&& apk add --virtual .build-deps mariadb-dev \
        zlib-dev jpeg-dev gcc g++ musl-dev gettext \
        && rm -rf /var/cache/apk/* \
        && pip wheel -r requirements.txt --wheel-dir=/svc/wheels

#########
# FINAL #
#########

# pull official base image
FROM python:3.10.5-alpine3.16


RUN apk add jpeg-dev zlib-dev gettext git mariadb-connector-c-dev curl
    
COPY --from=base /svc /svc

WORKDIR /svc
RUN pip install --no-index --find-links=/svc/wheels -r requirements.txt


##################
# create directory for the app user
RUN mkdir -p /home/nq

# create the app user
RUN addgroup -S nq && adduser -S nq -G nq

# create the appropriate directories
ENV HOME=/home/nq
#ENV APP_HOME=/home/nq/web

RUN mkdir -p $HOME/backup/nq
RUN mkdir -p $HOME/backup/db
RUN mkdir $HOME/log

#RUN #mkdir $APP_HOME
RUN mkdir $HOME/media
#RUN mkdir $HOME/media/reports_qr
#RUN mkdir $HOME/media/qr_codes
RUN mkdir $HOME/media/clients
#RUN mkdir $HOME/media/qr_devices_codes


RUN mkdir $HOME/static
RUN mkdir $HOME/db

WORKDIR $HOME


# copy entrypoint-prod.sh
COPY ./entrypoint.sh $HOME

RUN chmod +x *.sh
# copy project
COPY . $HOME

# chown all the files to the app user
RUN chown -R nq:nq $HOME
#RUN chmod -R 777 $APP_HOME
# change to the app user
USER nq

# run entrypoint.prod.sh

ENTRYPOINT ["sh", "/home/nq/entrypoint.sh"]