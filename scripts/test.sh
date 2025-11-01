#!/bin/bash

# Script d'aide pour tester find-empty-folder
# Usage: ./scripts/test.sh [command]

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
print_header() {
    echo -e "\n${BLUE}═══════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Test functions
run_all_tests() {
    print_header "Running All Tests"
    uv run pytest --cov=find_empty_folder --cov-report=term-missing --cov-report=html
    print_success "All tests completed"
}

run_unit_tests() {
    print_header "Running Unit Tests"
    uv run pytest tests/test_core.py::TestFindEmptyDirectories -v
    uv run pytest tests/test_core.py::TestDeleteFolders -v
}

run_coverage() {
    print_header "Generating Coverage Report"
    uv run pytest --cov=find_empty_folder --cov-report=html --cov-report=term-missing
    
    # Open HTML report
    if command -v open &> /dev/null; then
        open htmlcov/index.html
    elif command -v xdg-open &> /dev/null; then
        xdg-open htmlcov/index.html
    else
        print_info "Coverage report generated in htmlcov/index.html"
    fi
}

test_symlinks() {
    print_header "Testing Symlink Handling"
    
    # Create test environment
    TEST_DIR="/tmp/test-symlinks-$$"
    mkdir -p "$TEST_DIR/real-dir"
    echo "test content" > "$TEST_DIR/real-dir/file.txt"
    ln -s "$TEST_DIR/real-dir" "$TEST_DIR/link-dir"
    mkdir -p "$TEST_DIR/empty-dir"
    
    print_info "Test directory created: $TEST_DIR"
    
    # Run tests
    print_info "Testing without following symlinks..."
    uv run find-empty-folder --input-dir "$TEST_DIR" --verbose
    
    print_info "\nTesting with following symlinks..."
    uv run find-empty-folder --input-dir "$TEST_DIR" --follow-symlinks --verbose
    
    # Cleanup
    rm -rf "$TEST_DIR"
    print_success "Symlink tests completed"
}

test_dry_run() {
    print_header "Testing Dry-Run Mode"
    
    # Create test environment
    TEST_DIR="/tmp/test-dryrun-$$"
    mkdir -p "$TEST_DIR"/{empty1,empty2,empty3}
    
    print_info "Created test directories in $TEST_DIR"
    
    # Run dry-run
    uv run find-empty-folder --input-dir "$TEST_DIR" --dry-run
    
    # Verify nothing was deleted
    if [ -d "$TEST_DIR/empty1" ] && [ -d "$TEST_DIR/empty2" ] && [ -d "$TEST_DIR/empty3" ]; then
        print_success "Dry-run mode working correctly (no files deleted)"
    else
        print_error "Dry-run mode failed (files were deleted!)"
        exit 1
    fi
    
    # Cleanup
    rm -rf "$TEST_DIR"
}

test_verbose() {
    print_header "Testing Verbose Mode"
    
    # Create test environment
    TEST_DIR="/tmp/test-verbose-$$"
    mkdir -p "$TEST_DIR"/{a/b/c,d,e/f}
    touch "$TEST_DIR/e/.DS_Store"
    
    print_info "Created test structure in $TEST_DIR"
    
    # Run verbose
    uv run find-empty-folder --input-dir "$TEST_DIR" --verbose --show-size
    
    # Cleanup
    rm -rf "$TEST_DIR"
    print_success "Verbose mode test completed"
}

test_performance() {
    print_header "Performance Test"
    
    # Create large test structure
    TEST_DIR="/tmp/test-perf-$$"
    print_info "Creating large directory structure (this may take a moment)..."
    
    python3 << EOF
import os
from pathlib import Path

base = Path('$TEST_DIR')
base.mkdir(exist_ok=True)

for i in range(50):
    for j in range(10):
        d = base / f'level1_{i}' / f'level2_{j}'
        d.mkdir(parents=True, exist_ok=True)
        # Some with ignorable files
        if i % 3 == 0:
            (d / '.DS_Store').touch()

print(f"Created {50 * 10} directories")
EOF
    
    print_info "Running find-empty-folder..."
    time uv run find-empty-folder --input-dir "$TEST_DIR" --verbose
    
    # Cleanup
    print_info "Cleaning up..."
    rm -rf "$TEST_DIR"
    print_success "Performance test completed"
}

test_edge_cases() {
    print_header "Testing Edge Cases"
    
    # Unicode test
    print_info "Testing Unicode directory names..."
    TEST_DIR="/tmp/test-unicode-$$"
    mkdir -p "$TEST_DIR/émoji_🎉_test"
    uv run find-empty-folder --input-dir "$TEST_DIR" -v
    rm -rf "$TEST_DIR"
    print_success "Unicode test passed"
    
    # Deep nesting
    print_info "Testing deep nesting..."
    TEST_DIR="/tmp/test-deep-$$"
    mkdir -p "$TEST_DIR/a/b/c/d/e/f/g/h/i/j"
    uv run find-empty-folder --input-dir "$TEST_DIR" -v
    rm -rf "$TEST_DIR"
    print_success "Deep nesting test passed"
}

run_quick_check() {
    print_header "Quick Check (Fast Tests Only)"
    uv run pytest tests/test_core.py::TestFindEmptyDirectories::test_find_empty_directories_simple -v
    uv run pytest tests/test_core.py::TestFindEmptyDirectories::test_ignore_patterns_work -v
    uv run pytest tests/test_core.py::TestDeleteFolders::test_delete_single_folder -v
    print_success "Quick check completed"
}

install_deps() {
    print_header "Installing Dependencies"
    uv pip install -e .[test]
    print_success "Dependencies installed"
}

clean() {
    print_header "Cleaning Test Artifacts"
    rm -rf htmlcov/ .pytest_cache/ .coverage
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
    print_success "Cleanup completed"
}

show_help() {
    cat << EOF
${BLUE}find-empty-folder Test Helper${NC}

${GREEN}Usage:${NC}
    ./scripts/test.sh [command]

${GREEN}Commands:${NC}
    all             Run all tests with coverage
    unit            Run unit tests only
    coverage        Generate and open coverage report
    symlinks        Test symlink handling
    dry-run         Test dry-run mode
    verbose         Test verbose output
    performance     Run performance test with large directory structure
    edge-cases      Test edge cases (unicode, deep nesting, etc.)
    quick           Run quick sanity check (fast tests only)
    install         Install test dependencies
    clean           Clean test artifacts and cache
    help            Show this help message

${GREEN}Examples:${NC}
    ./scripts/test.sh all           # Run all tests
    ./scripts/test.sh quick         # Quick sanity check
    ./scripts/test.sh coverage      # Generate coverage report
    ./scripts/test.sh symlinks      # Test symlink handling

${YELLOW}Tip:${NC} Run './scripts/test.sh quick' before committing changes.
EOF
}

# Main script
case "${1:-help}" in
    all)
        run_all_tests
        ;;
    unit)
        run_unit_tests
        ;;
    coverage)
        run_coverage
        ;;
    symlinks)
        test_symlinks
        ;;
    dry-run)
        test_dry_run
        ;;
    verbose)
        test_verbose
        ;;
    performance)
        test_performance
        ;;
    edge-cases)
        test_edge_cases
        ;;
    quick)
        run_quick_check
        ;;
    install)
        install_deps
        ;;
    clean)
        clean
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac