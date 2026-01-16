#!/usr/bin/env bash
# Setup plan files for the current feature

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

# Get feature from environment or git branch
if [ -n "$SPECIFY_FEATURE" ]; then
    FEATURE_NAME="$SPECIFY_FEATURE"
elif command_exists git && git rev-parse --git-dir > /dev/null 2>&1; then
    BRANCH=$(get_git_branch)
    FEATURE_NAME="$(echo "${BRANCH}" | sed 's/^[0-9]*-//' | sed 's/-/_/g')"
else
    log_error "Could not determine feature. Set SPECIFY_FEATURE environment variable."
    exit 1
fi

FEATURE_DIR=$(get_feature_dir "${FEATURE_NAME}")

if [ ! -d "${FEATURE_DIR}" ]; then
    log_error "Feature directory not found: ${FEATURE_DIR}"
    exit 1
fi

log_info "Setting up plan for feature: ${FEATURE_NAME}"

# Create plan file from template
if [ -f ".specify/templates/plan-template.md" ]; then
    cp ".specify/templates/plan-template.md" "${FEATURE_DIR}/plan.md"
    log_success "Created plan.md from template"
fi

# Create contracts directory
mkdir -p "${FEATURE_DIR}/contracts"

# Create data model file
touch "${FEATURE_DIR}/data-model.md"
log_success "Created data-model.md"

# Create research file
touch "${FEATURE_DIR}/research.md"
log_success "Created research.md"

log_success "Plan setup complete!"
