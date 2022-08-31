#!/bin/sh

# echo "elasticsearch indexing .."
# python manage.py search_index --rebuild -f

echo "collect static .."
python manage.py collectstatic --noinput


exec "$@"