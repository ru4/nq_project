#!/bin/sh

# echo "elasticsearch indexing .."
# python manage.py search_index --rebuild -f
if [ "$DATABASE" = "mysql" ]
then
    echo "Waiting for mysql..."

    while ! nc -z $SQL_HOST $SQL_PORT; do
      sleep 0.1
    done

    echo "mysql started"
fi

echo "collect static .."
#python manage.py collectstatic --noinput


exec "$@"