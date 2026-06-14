@echo off
set PROJECT_ID=your-gcp-project-id
set REGION=us-central1
set SERVICE=enterprise-agent
set IMAGE=gcr.io/%PROJECT_ID%/%SERVICE%

echo Setting GCP project...
gcloud config set project %PROJECT_ID%

echo Enabling APIs...
gcloud services enable run.googleapis.com containerregistry.googleapis.com cloudbuild.googleapis.com

echo Building image...
docker build -t %IMAGE%:latest .

echo Authenticating Docker...
gcloud auth configure-docker

echo Pushing image...
docker push %IMAGE%:latest

echo Deploying to Cloud Run...
gcloud run deploy %SERVICE% --image %IMAGE%:latest --platform managed --region %REGION% --allow-unauthenticated --memory 2Gi --cpu 1 --timeout 300 --set-env-vars GEMINI_API_KEY=%GEMINI_API_KEY%,QDRANT_HOST=localhost,QDRANT_PORT=6333,SQLITE_DB_PATH=/app/data/financial.db

echo Done. Getting URL...
gcloud run services describe %SERVICE% --platform managed --region %REGION% --format "value(status.url)"