#!/usr/bin/env bash

# CPU-only Azure Container Apps deployment for the CAMI FastAPI service.
# This file is intentionally written so you can run it line by line.
#
# Start by running the exports below in your terminal. Then run each command
# block one at a time.

export OPENAI_API_KEY="${OPENAI_API_KEY:-your_openai_api_key_here}"

export RG="${RG:-rg-cami-api}"
export LOC="${LOC:-eastus}"
export ACR_NAME="${ACR_NAME:-camiapi$RANDOM}"
export IMG="${IMG:-cami-api:1}"
export ENV_NAME="${ENV_NAME:-env-cami-api}"
export APP_NAME="${APP_NAME:-cami-api}"
export PORT="${PORT:-8001}"

# 1. Create the resource group.
az group create -n "$RG" -l "$LOC"

# 2. Create an Azure Container Registry.
az acr create -n "$ACR_NAME" -g "$RG" --sku Basic

# 3. Log Docker in to the registry.
az acr login -n "$ACR_NAME"

# 4. Build the Docker image.
docker build -t "$ACR_NAME.azurecr.io/$IMG" .

# 5. Push the Docker image.
docker push "$ACR_NAME.azurecr.io/$IMG"

# 6. Create a Container Apps environment.
az containerapp env create \
  -g "$RG" \
  -n "$ENV_NAME" \
  -l "$LOC"

# 7. Get the registry username.
export ACR_USER="$(az acr credential show -n "$ACR_NAME" --query username -o tsv)"

# 8. Get the registry password.
export ACR_PASS="$(az acr credential show -n "$ACR_NAME" --query "passwords[0].value" -o tsv)"

# 9. Create the Container App.
az containerapp create \
  -g "$RG" \
  -n "$APP_NAME" \
  --environment "$ENV_NAME" \
  --image "$ACR_NAME.azurecr.io/$IMG" \
  --registry-server "$ACR_NAME.azurecr.io" \
  --registry-username "$ACR_USER" \
  --registry-password "$ACR_PASS" \
  --ingress external \
  --target-port "$PORT" \
  --cpu 1.0 \
  --memory 2Gi \
  --min-replicas 1 \
  --max-replicas 1 \
  --secrets openai-api-key="$OPENAI_API_KEY" \
  --env-vars OPENAI_API_KEY=secretref:openai-api-key PORT="$PORT"

# 10. Get the public hostname.
export FQDN="$(az containerapp show -g "$RG" -n "$APP_NAME" --query properties.configuration.ingress.fqdn -o tsv)"

# 11. Print the API URL.
echo "API URL: https://$FQDN"

# 12. Test the health endpoint.
curl -fsS "https://$FQDN/health"

# 13. Create a session.
curl -X POST "https://$FQDN/sessions" \
  -H "Content-Type: application/json" \
  -d '{
    "goal": "reducing alcohol consumption",
    "behavior": "drinking alcohol",
    "model": "gpt-4o"
  }'

# 14. Continue a session.
# Replace <session_id> with the session_id returned by step 13.
curl -X POST "https://$FQDN/sessions/<session_id>/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I do not really think my drinking is a problem."
  }'
