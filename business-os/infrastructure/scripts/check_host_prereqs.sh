#!/usr/bin/env bash
# scripts/check_host_prereqs.sh
# Non-destructive host prerequisite and port preflight check for Business OS.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m'

PASSES=0
WARNINGS=0
FAILURES=0
HARD_BLOCKER_FAILURES=0

log_pass() {
    echo -e "${GREEN}[PASS]${NC} $1"
    PASSES=$((PASSES + 1))
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
    WARNINGS=$((WARNINGS + 1))
}

log_fail() {
    echo -e "${RED}[FAIL]${NC} $1"
    FAILURES=$((FAILURES + 1))
}

log_blocker_fail() {
    log_fail "$1"
    HARD_BLOCKER_FAILURES=$((HARD_BLOCKER_FAILURES + 1))
}

# Compare dotted major.minor version: version_ge <actual> <req_major> <req_minor>
version_ge() {
    local actual="$1" req_maj="$2" req_min="$3"
    local maj min _
    IFS='.' read -r maj min _ <<< "$actual"
    maj="${maj:-0}"
    min="${min:-0}"
    if (( maj > req_maj )) || (( maj == req_maj && min >= req_min )); then
        return 0
    fi
    return 1
}

echo "=========================================="
echo "  Business OS Host Prerequisites Check"
echo "=========================================="
echo ""
echo "--- Hard Blockers ---"

# 1. docker + daemon
if command -v docker >/dev/null 2>&1; then
    if docker info >/dev/null 2>&1; then
        log_pass "docker + daemon available ($(docker --version 2>/dev/null | head -n1))"
    else
        log_blocker_fail "docker installed but daemon is unreachable"
    fi
else
    log_blocker_fail "docker not found"
fi

# 2. docker compose (>=2.20)
if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
    COMPOSE_VERSION=$(docker compose version --short 2>/dev/null | sed 's/^v//' || true)
    if [[ -z "$COMPOSE_VERSION" ]]; then
        COMPOSE_VERSION=$(docker compose version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -n1 || true)
    fi
    if [[ -n "$COMPOSE_VERSION" ]] && version_ge "$COMPOSE_VERSION" 2 20; then
        log_pass "docker compose >=2.20: $COMPOSE_VERSION"
    else
        log_blocker_fail "docker compose ${COMPOSE_VERSION:-unknown} (<2.20 required)"
    fi
else
    log_blocker_fail "docker compose not found"
fi

# 3. uv
if command -v uv >/dev/null 2>&1; then
    UV_VERSION=$(uv --version 2>/dev/null | awk '{print $2}' || echo "unknown")
    log_pass "uv available: $UV_VERSION"
else
    log_blocker_fail "uv not found"
fi

# 4. ffmpeg
if command -v ffmpeg >/dev/null 2>&1; then
    FFMPEG_VERSION=$(ffmpeg -version 2>/dev/null | head -n1 | awk '{print $3}' || echo "unknown")
    log_pass "ffmpeg available: $FFMPEG_VERSION"
else
    log_blocker_fail "ffmpeg not found"
fi

# 5. ollama + model qwen3.5:9b-q4_K_M
if command -v ollama >/dev/null 2>&1; then
    if OLLAMA_LIST=$(ollama list 2>/dev/null); then
        if echo "$OLLAMA_LIST" | grep -q "qwen3.5:9b-q4_K_M"; then
            log_pass "ollama + model qwen3.5:9b-q4_K_M available"
        else
            log_warn "ollama available, but model qwen3.5:9b-q4_K_M not present in 'ollama list'"
        fi
    else
        log_warn "ollama binary present, but 'ollama list' failed (daemon unreachable)"
    fi
else
    log_blocker_fail "ollama not found"
fi

echo ""
echo "--- Runtime & Resource Checks ---"

# 6. python3 (>=3.12, warn on 3.14 skew)
if command -v python3 >/dev/null 2>&1; then
    PYTHON_VERSION=$(python3 --version 2>/dev/null | awk '{print $2}' || echo "")
    if [[ -z "$PYTHON_VERSION" ]]; then
        log_fail "python3 version unknown"
    elif ! version_ge "$PYTHON_VERSION" 3 12; then
        log_fail "python3 $PYTHON_VERSION (<3.12 required)"
    elif [[ "$PYTHON_VERSION" == 3.14* ]]; then
        log_warn "python3 $PYTHON_VERSION (3.14 runtime skew detected; Phase 5.8 compete requires >=3.12,<3.13 via uv)"
    else
        log_pass "python3 >=3.12: $PYTHON_VERSION"
    fi
else
    log_fail "python3 not found"
fi

# 7. node (>=22, warn on 26 skew)
if command -v node >/dev/null 2>&1; then
    NODE_VERSION=$(node --version 2>/dev/null | sed 's/^v//' || echo "")
    if [[ -z "$NODE_VERSION" ]]; then
        log_fail "node version unknown"
    elif ! version_ge "$NODE_VERSION" 22 0; then
        log_fail "node v$NODE_VERSION (<22 required)"
    elif [[ "$NODE_VERSION" == 26* ]]; then
        log_warn "node v$NODE_VERSION (Node 26 skew detected; verify Next.js/spoke compatibility)"
    else
        log_pass "node >=22: v$NODE_VERSION"
    fi
else
    log_fail "node not found"
fi

# 8. RAM (>=18 GiB available)
if RAM_AVAIL_MIB=$(free -m 2>/dev/null | awk '/^Mem:/ {print $7}'); then
    if [[ "$RAM_AVAIL_MIB" =~ ^[0-9]+$ ]]; then
        RAM_AVAIL_GIB=$((RAM_AVAIL_MIB / 1024))
        if (( RAM_AVAIL_GIB < 18 )); then
            log_warn "available RAM ${RAM_AVAIL_GIB} GiB (<18 GiB recommended; core + dashboard + 1-2 profiles <= 21 GiB)"
        else
            log_pass "available RAM: ${RAM_AVAIL_GIB} GiB (>=18 GiB)"
        fi
    else
        log_warn "unable to parse available RAM"
    fi
else
    log_warn "free command unavailable; skipping RAM check"
fi

# 9. Disk (>=50 GiB free)
if DISK_FREE_GIB=$(df -BG "$WORKSPACE_ROOT" 2>/dev/null | awk 'NR==2 {gsub("G","",$4); print $4}'); then
    if [[ "$DISK_FREE_GIB" =~ ^[0-9]+$ ]]; then
        if (( DISK_FREE_GIB < 50 )); then
            log_fail "available disk ${DISK_FREE_GIB} GiB (<50 GiB required)"
        else
            log_pass "available disk: ${DISK_FREE_GIB} GiB (>=50 GiB)"
        fi
    else
        log_warn "unable to parse available disk space"
    fi
else
    log_warn "df command failed; skipping disk check"
fi

# 10. VRAM (nvidia-smi >=8000 MiB)
if command -v nvidia-smi >/dev/null 2>&1; then
    VRAM_MIB=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits 2>/dev/null | head -n1 | tr -d '[:space:]' || true)
    if [[ "$VRAM_MIB" =~ ^[0-9]+$ ]]; then
        if (( VRAM_MIB < 8000 )); then
            log_warn "GPU VRAM ${VRAM_MIB} MiB (<8000 MiB recommended)"
        else
            log_pass "GPU VRAM: ${VRAM_MIB} MiB (>=8000 MiB)"
        fi
    else
        log_warn "nvidia-smi returned non-numeric VRAM output: ${VRAM_MIB:-empty}"
    fi
else
    log_warn "nvidia-smi not found (no NVIDIA GPU detected or driver missing)"
fi

echo ""
echo "--- Port Preflight (26 Registry Ports via ss -ltnH) ---"

PORTS=(
    13000 13307 15432 16333 16334 16379
    18000 18010
    18100 18101
    18200 18201
    18300 18301 18302
    18400 18401 18410
    18500
    18600
    18700 18701
    18800 18801 18810 18811
)

if command -v ss >/dev/null 2>&1; then
    SS_OUT=$(ss -ltnH 2>/dev/null || true)
    for port in "${PORTS[@]}"; do
        if echo "$SS_OUT" | grep -qE ":${port}([[:space:]]|$)"; then
            log_warn "Port $port already bound on host"
        else
            log_pass "Port $port free"
        fi
    done
else
    log_warn "ss command not found; skipping 26-port preflight"
fi

echo ""
echo "=========================================="
echo "  Summary"
echo "=========================================="
echo -e "  ${GREEN}Passed:${NC}   $PASSES"
echo -e "  ${YELLOW}Warnings:${NC} $WARNINGS"
echo -e "  ${RED}Failures:${NC} $FAILURES (hard blockers: $HARD_BLOCKER_FAILURES)"

if (( HARD_BLOCKER_FAILURES > 0 )); then
    echo "  RESULT: BLOCKED (exit 1)"
    exit 1
fi

echo "  RESULT: READY (exit 0)"
exit 0
