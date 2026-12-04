#!/usr/bin/env bash
# Build app/ for linux/amd64, push :<git-sha> and :latest, and point the Lambda at the new image.
set -euo pipefail

export AWS_PROFILE="${AWS_PROFILE:-default}"
export AWS_REGION="${AWS_REGION:-us-east-2}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

REPO_URL="$(terraform -chdir="$ROOT" output -raw ecr_repository_url)"
FUNCTION="$(terraform -chdir="$ROOT" output -raw lambda_function_name)"
REGISTRY="${REPO_URL%%/*}"
SHA="$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || date +%Y%m%d%H%M%S)"

aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$REGISTRY"
docker build --platform linux/amd64 -t "$REPO_URL:$SHA" -t "$REPO_URL:latest" "$ROOT/app"
docker push "$REPO_URL:$SHA"
docker push "$REPO_URL:latest"

aws lambda update-function-code --function-name "$FUNCTION" --image-uri "$REPO_URL:$SHA" >/dev/null
aws lambda wait function-updated --function-name "$FUNCTION"
echo "Lambda $FUNCTION now runs $REPO_URL:$SHA"
