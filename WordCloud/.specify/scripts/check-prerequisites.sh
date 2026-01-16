#!/usr/bin/env bash
# Check prerequisites for Spec Kit development

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

log_info "Checking prerequisites..."

# Check git
if command_exists git; then
    log_success "Git is installed: $(git --version)"
else
    log_warning "Git not found. Version control features will be limited."
fi

# Check Python
if command_exists python3 || command_exists python; then
    PYTHON_CMD=$(command_exists python3 && echo "python3" || echo "python")
    log_success "Python is installed: $($PYTHON_CMD --version)"
else
    log_error "Python not found. Please install Python 3.11+"
    exit 1
fi

# Check uv (optional but recommended)
if command_exists uv; then
    log_success "uv is installed: $(uv --version)"
else
    log_warning "uv not found. Install with: pip install uv"
fi

# Check for Claude Code
if command_exists claude; then
    log_success "Claude Code is installed"
else
    log_info "Claude Code not found. Other AI agents may be used."
fi

log_success "Prerequisite check complete!"
