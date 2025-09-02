#!/bin/bash

# Generate package-lock.json for frontend

echo "📦 Generating package-lock.json for frontend..."

# Create a temporary container to generate the lock file
docker run --rm -v $(pwd)/frontend:/app -w /app node:18-alpine sh -c "
  npm install --package-lock-only
  echo 'package-lock.json generated successfully'
"

echo "✅ package-lock.json created in frontend directory"