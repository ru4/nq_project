#!/bin/sh

# echo "elasticsearch indexing .."
# python manage.py search_index --rebuild -f
if [ "$DATABASE" = "mysql" ]
then
    echo "Waiting for mysql..."

    while ! (echo > /dev/tcp/$SQL_HOST/$SQL_PORT) >/dev/null 2>&1; do
      sleep 0.1
    done

    echo "mysql started"
fi

echo "collect static .."
python manage.py collectstatic --noinput

python manage.py migrate
exec "$@"