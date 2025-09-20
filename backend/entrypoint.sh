#!/bin/bash
set -e

# Wait for database
echo "Waiting for database..."
while ! pg_isready -h db -p 5432 -U postgres; do
  echo "Database is unavailable - sleeping"
  sleep 1
done
echo "Database is up - continuing"

# Run migrations only when enabled
if [ "${RUN_MIGRATIONS:-false}" = "true" ]; then
  echo "Running database migrations..."
  python manage.py migrate --noinput

  echo "Ensuring default admin user exists..."
  python manage.py shell -c "
from django.contrib.auth import get_user_model;
User = get_user_model();
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin')
"
else
  echo "Skipping database migrations (RUN_MIGRATIONS=${RUN_MIGRATIONS:-false})."
fi

# Execute the main command
exec "$@"
