#!/usr/bin/env bash

set -euo pipefail

# Resolve business-os root containing docker-compose.yml
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"

# Always-on profiles and available domain profiles
PROFILES=("core" "dashboard")
ALL_DOMAIN_PROFILES=("finance" "support" "reputation" "marketing" "sales" "inbox" "receptionist" "research")
DOMAIN_PROFILES=()
SKIP_PROMPT=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        -y|--yes)
            SKIP_PROMPT=true
            shift
            ;;
        all)
            DOMAIN_PROFILES+=("${ALL_DOMAIN_PROFILES[@]}")
            shift
            ;;
        finance|support|reputation|marketing|sales|inbox|receptionist|research)
            DOMAIN_PROFILES+=("$1")
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [-y|--yes] [all | <domain-profile> ...]"
            echo "Domain profiles: ${ALL_DOMAIN_PROFILES[*]}"
            exit 0
            ;;
        *)
            echo "Error: Unknown argument or profile '$1'" >&2
            echo "Valid domain profiles: ${ALL_DOMAIN_PROFILES[*]} | all" >&2
            exit 1
            ;;
    esac
done

# Deduplicate requested domain profiles while preserving order
UNIQUE_DOMAINS=()
for p in "${DOMAIN_PROFILES[@]}"; do
    already=false
    for existing in "${UNIQUE_DOMAINS[@]}"; do
        if [[ "$existing" == "$p" ]]; then
            already=true
            break
        fi
    done
    if [[ "$already" == false ]]; then
        UNIQUE_DOMAINS+=("$p")
    fi
done

DOMAIN_COUNT=${#UNIQUE_DOMAINS[@]}
if [[ $DOMAIN_COUNT -gt 2 ]]; then
    echo "WARNING: Starting $DOMAIN_COUNT domain profiles can exceed the 21 GiB concurrency envelope (full 10-profile stack cap is ~33.75 GiB)." >&2
    if [[ "$SKIP_PROMPT" != true ]]; then
        read -r -p "Continue? [y/N]: " REPLY
        if [[ ! "$REPLY" =~ ^[Yy]$ ]]; then
            echo "Aborted."
            exit 0
        fi
    fi
fi

PROFILES+=("${UNIQUE_DOMAINS[@]}")
PROFILE_FLAGS=()
for profile in "${PROFILES[@]}"; do
    PROFILE_FLAGS+=("--profile" "$profile")
done

echo "Starting business-os with profiles: ${PROFILES[*]}"
docker compose -f docker-compose.yml "${PROFILE_FLAGS[@]}" up -d

echo "Current service status:"
docker compose -f docker-compose.yml "${PROFILE_FLAGS[@]}" ps