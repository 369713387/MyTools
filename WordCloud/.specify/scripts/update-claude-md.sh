#!/usr/bin/env bash
# Update CLAUDE.md with current feature information

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

CLAUDE_MD="CLAUDE.md"

# Check if CLAUDE.md exists
if [ ! -f "${CLAUDE_MD}" ]; then
    log_error "CLAUDE.md not found. Please run specify init first."
    exit 1
fi

# Get current feature
if [ -n "$SPECIFY_FEATURE" ]; then
    FEATURE_NAME="$SPECIFY_FEATURE"
elif command_exists git && git rev-parse --git-dir > /dev/null 2>&1; then
    BRANCH=$(get_git_branch)
    FEATURE_NAME="$(echo "${BRANCH}" | sed 's/^[0-9]*-//' | sed 's/-/_/g')"
else
    log_warning "Could not determine current feature"
    exit 0
fi

log_info "Current feature: ${FEATURE_NAME}"
log_info "Run the following commands in Claude Code:"
echo ""
echo "  1. /speckit.specify - Define requirements"
echo "  2. /speckit.clarify - Clarify ambiguities"
echo "  3. /speckit.plan - Create technical plan"
echo "  4. /speckit.tasks - Generate task breakdown"
echo "  5. /speckit.implement - Execute implementation"
echo ""
