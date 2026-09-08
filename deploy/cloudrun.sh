#!/usr/bin/env bash
# Deploys Quetzal to Cloud Run + Cloud SQL (Postgres).
#
# Prerequisites (run once):
#   gcloud auth login
#   gcloud config set project <PROJECT_ID>
#
# KNOWN LIMITATION: ChromaDB is a local-disk vector store. Cloud Run's
# filesystem is ephemeral and wiped on every redeploy/cold restart, and
# instances don't share disk. --min-instances=1 --max-instances=1 below
# keeps the backend on one warm instance so uploaded docs survive between
# requests, but a redeploy still clears them — you'd re-upload PDFs
# after each deploy. For real production use, swap ChromaDB for a hosted
# vector store (e.g. pgvector on the same Cloud SQL instance, or a managed
# service) rather than fighting Cloud Run's storage model.
#
# Fill in the variables below, then run: bash deploy/cloudrun.sh
set -euo pipefail

PROJECT_ID="your-gcp-project-id"
REGION="us-central1"
REPO="quetzal"                     # Artifact Registry repo name
DB_INSTANCE="quetzal-db"
DB_NAME="quetzal"
DB_USER="quetzal"
DB_PASSWORD="change-me"            # use `gcloud secrets` for anything real
OPENAI_API_KEY="sk-..."            # your real key

# --- one-time setup ---------------------------------------------------------
gcloud services enable run.googleapis.com sqladmin.googleapis.com \
  artifactregistry.googleapis.com --project "$PROJECT_ID"

gcloud artifacts repositories create "$REPO" \
  --repository-format=docker --location="$REGION" \
  --project "$PROJECT_ID" || true

gcloud sql instances create "$DB_INSTANCE" \
  --database-version=POSTGRES_16 --tier=db-f1-micro \
  --region="$REGION" --project "$PROJECT_ID" || true

gcloud sql databases create "$DB_NAME" --instance="$DB_INSTANCE" --project "$PROJECT_ID" || true
gcloud sql users create "$DB_USER" --instance="$DB_INSTANCE" \
  --password="$DB_PASSWORD" --project "$PROJECT_ID" || true

CONNECTION_NAME=$(gcloud sql instances describe "$DB_INSTANCE" \
  --project "$PROJECT_ID" --format='value(connectionName)')

# --- backend -----------------------------------------------------------------
BACKEND_IMAGE="$REGION-docker.pkg.dev/$PROJECT_ID/$REPO/backend"
docker build -t "$BACKEND_IMAGE" ./backend
docker push "$BACKEND_IMAGE"

gcloud run deploy quetzal-backend \
  --image "$BACKEND_IMAGE" \
  --region "$REGION" --project "$PROJECT_ID" \
  --add-cloudsql-instances "$CONNECTION_NAME" \
  --set-env-vars "OPENAI_API_KEY=$OPENAI_API_KEY" \
  --set-env-vars "DATABASE_URL=postgresql://$DB_USER:$DB_PASSWORD@/$DB_NAME?host=/cloudsql/$CONNECTION_NAME" \
  --min-instances=1 --max-instances=1 \
  --allow-unauthenticated

BACKEND_URL=$(gcloud run services describe quetzal-backend \
  --region "$REGION" --project "$PROJECT_ID" --format='value(status.url)')

# --- frontend ------------------------------------------------------------
FRONTEND_IMAGE="$REGION-docker.pkg.dev/$PROJECT_ID/$REPO/frontend"
docker build -t "$FRONTEND_IMAGE" --build-arg VITE_API_URL="$BACKEND_URL" ./frontend
docker push "$FRONTEND_IMAGE"

gcloud run deploy quetzal-frontend \
  --image "$FRONTEND_IMAGE" \
  --region "$REGION" --project "$PROJECT_ID" \
  --allow-unauthenticated

FRONTEND_URL=$(gcloud run services describe quetzal-frontend \
  --region "$REGION" --project "$PROJECT_ID" --format='value(status.url)')

# --- close the loop: let the backend accept requests from the frontend's origin
gcloud run services update quetzal-backend \
  --region "$REGION" --project "$PROJECT_ID" \
  --set-env-vars "ALLOWED_ORIGINS=$FRONTEND_URL"

echo "Backend:  $BACKEND_URL"
echo "Frontend: $FRONTEND_URL"
