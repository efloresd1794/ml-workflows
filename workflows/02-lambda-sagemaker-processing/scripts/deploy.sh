#!/usr/bin/env bash
# Apply with confirmation. First run: the ECR repo must exist before the image can be pushed,
# so the script creates only the repo, then waits for you to push the image.
set -euo pipefail

export AWS_PROFILE="${AWS_PROFILE:-default}"
export AWS_REGION="${AWS_REGION:-us-east-2}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

terraform -chdir="$ROOT" init -input=false >/dev/null

read -r -p "Create the ECR repository first? (yes/no) " answer
[[ "$answer" == "yes" ]] || { echo "Aborted."; exit 1; }
terraform -chdir="$ROOT" apply -input=false -target=module.ecr

read -r -p "Run scripts/build_and_push.sh now, then press Enter to apply the full stack. "

read -r -p "Apply the full stack? (yes/no) " answer
[[ "$answer" == "yes" ]] || { echo "Aborted."; exit 1; }
terraform -chdir="$ROOT" apply -input=false
