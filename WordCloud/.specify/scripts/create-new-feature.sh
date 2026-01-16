#!/usr/bin/env bash
# Create a new feature branch and directory

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

if [ -z "$1" ]; then
    log_error "Usage: $0 <feature-name>"
    exit 1
fi

FEATURE_NAME="$1"
FEATURE_DIR=$(get_feature_dir "${FEATURE_NAME}")

log_info "Creating new feature: ${FEATURE_NAME}"

# Create feature directory
mkdir -p "${FEATURE_DIR}"
log_success "Created directory: ${FEATURE_DIR}"

# Create spec file from template
if [ -f ".specify/templates/spec-template.md" ]; then
    cp ".specify/templates/spec-template.md" "${FEATURE_DIR}/spec.md"
    log_success "Created spec.md from template"
fi

# Create git branch (if git is available)
if command_exists git && git rev-parse --git-dir > /dev/null 2>&1; then
    BRANCH_NAME="$(echo "${FEATURE_NAME}" | sed 's/_/-/g')"
    git checkout -b "${BRANCH_NAME}" 2>/dev/null || log_info "Branch may already exist"
    log_success "Created/checked out branch: ${BRANCH_NAME}"
fi

log_success "Feature '${FEATURE_NAME}' is ready for specification!"
