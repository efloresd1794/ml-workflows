#!/usr/bin/env bash
# Build the processing image from app/processing for linux/amd64 and push :<git-sha> and :latest.
set -euo pipefail

export AWS_PROFILE="${AWS_PROFILE:-default}"
export AWS_REGION="${AWS_REGION:-us-east-2}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

REPO_URL="$(terraform -chdir="$ROOT" output -raw ecr_repository_url)"
REGISTRY="${REPO_URL%%/*}"
SHA="$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || date +%Y%m%d%H%M%S)"

aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$REGISTRY"
docker build --platform linux/amd64 -t "$REPO_URL:$SHA" -t "$REPO_URL:latest" "$ROOT/app/processing"
docker push "$REPO_URL:$SHA"
docker push "$REPO_URL:latest"
echo "Pushed $REPO_URL:$SHA and :latest"
