#!/bin/bash
# SecureCLI Docker Entrypoint Script  
# Handles application initialization, GitHub integration, and universal language support

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Logging functions
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
}

info() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')] INFO: $1${NC}"
}

# Environment setup for GitHub integration
export SECURECLI_ENV=${SECURECLI_ENV:-production}
export PYTHONPATH="/app/src:$PYTHONPATH"
export SECURECLI_MODE=${SECURECLI_MODE:-"interactive"}
export SECURECLI_REPO=${SECURECLI_REPO:-""}
export SECURECLI_GITHUB_URL=${SECURECLI_GITHUB_URL:-""}
export SECURECLI_BRANCH=${SECURECLI_BRANCH:-"main"}
export SECURECLI_SCAN_MODE=${SECURECLI_SCAN_MODE:-"comprehensive"}
export SECURECLI_FORMAT=${SECURECLI_FORMAT:-"md"}
export SECURECLI_OUTPUT=${SECURECLI_OUTPUT:-"/tmp/securecli-output"}
export SECURECLI_VERBOSE=${SECURECLI_VERBOSE:-"false"}
export SECURECLI_FILE_BY_FILE=${SECURECLI_FILE_BY_FILE:-"false"}

log "🔐 SecureCLI Container Starting with GitHub Integration..."
log "Environment: $SECURECLI_ENV | Mode: $SECURECLI_MODE"

# Ensure output directory exists
mkdir -p "$(dirname "$SECURECLI_OUTPUT")"

# Function to run SecureCLI with common parameters
run_securecli() {
    local extra_args="$*"
    
    if [ "$SECURECLI_VERBOSE" = "true" ]; then
        extra_args="$extra_args --verbose"
    fi
    
    python3 -m securecli.main \
        --format="$SECURECLI_FORMAT" \
        --output="$SECURECLI_OUTPUT" \
        $extra_args
}

# Wait for dependencies with better error handling
wait_for_service() {
    local host=$1
    local port=$2
    local service=$3
    local timeout=${4:-30}
    
    info "Waiting for $service at $host:$port..."
    
    for i in $(seq 1 $timeout); do
        if nc -z "$host" "$port" 2>/dev/null; then
            log "✅ $service is ready!"
            return 0
        fi
        sleep 1
    done
    
    error "❌ $service is not available after $timeout seconds"
    return 1
}

# Enhanced GitHub token validation
validate_github_access() {
    if [ -n "$GITHUB_TOKEN" ]; then
        log "✅ GitHub token configured"
        
        # Test GitHub API access
        if command -v curl >/dev/null 2>&1; then
            local response=$(curl -s -H "Authorization: token $GITHUB_TOKEN" \
                               -H "Accept: application/vnd.github.v3+json" \
                               https://api.github.com/user 2>/dev/null || echo "error")
            
            if [[ "$response" != "error" ]] && [[ ! "$response" =~ "Bad credentials" ]]; then
                log "✅ GitHub API access validated"
            else
                warn "⚠️  GitHub token may be invalid"
            fi
        fi
    else
        warn "⚠️  No GITHUB_TOKEN set - public repos only"
    fi
}

# Enhanced tool availability check for all languages
check_security_tools() {
    log "🔍 Checking comprehensive security tool availability..."
    
    # Core tools
    local core_tools=("semgrep" "gitleaks")
    
    # Language-specific tools
    local web2_tools=("bandit" "eslint" "npm" "pip" "gosec")
    local web3_tools=("slither" "mythril")
    local mobile_tools=("android-lint" "swiftlint")
    local systems_tools=("cppcheck" "valgrind" "cargo")
    local infra_tools=("hadolint" "tfsec" "yamllint")
    
    local available_count=0
    local total_count=0
    
    check_tool_category() {
        local category="$1"
        shift
        local tools=("$@")
        
        info "  📦 $category tools:"
        for tool in "${tools[@]}"; do
            total_count=$((total_count + 1))
            if command -v "$tool" >/dev/null 2>&1; then
                log "    ✅ $tool"
                available_count=$((available_count + 1))
            else
                warn "    ❌ $tool"
            fi
        done
    }
    
    check_tool_category "Core" "${core_tools[@]}"
    check_tool_category "Web2" "${web2_tools[@]}"
    check_tool_category "Web3" "${web3_tools[@]}"
    check_tool_category "Mobile" "${mobile_tools[@]}"
    check_tool_category "Systems" "${systems_tools[@]}"
    check_tool_category "Infrastructure" "${infra_tools[@]}"
    
    local coverage=$((available_count * 100 / total_count))
    log "🔧 Tool coverage: $available_count/$total_count ($coverage%)"
}

# Language detection validation
validate_language_support() {
    log "🌐 Validating universal language support..."
    
    python3 -c "
from securecli.languages import language_detector
import sys

try:
    # Test language detection
    languages = language_detector.languages
    total_langs = len(languages)
    
    # Count by category
    categories = {}
    for lang_info in languages.values():
        cat = lang_info.category.value
        categories[cat] = categories.get(cat, 0) + 1
    
    print(f'✅ Total languages supported: {total_langs}')
    print('📊 Language breakdown:')
    for cat, count in categories.items():
        print(f'   {cat}: {count} languages')
        
    # Test some key languages
    test_files = [
        'test.sol', 'test.py', 'test.js', 'test.ts', 'test.go', 
        'test.rs', 'test.java', 'test.vy', 'test.move', 'test.cairo'
    ]
    
    print('🧪 Testing key language detection:')
    for test_file in test_files:
        lang, confidence = language_detector.detect_language(test_file)
        print(f'   {test_file} -> {lang} ({confidence:.1f})')
        
except Exception as e:
    print(f'❌ Language support validation failed: {e}')
    sys.exit(1)
" || error "Language support validation failed"
}

# Check dependencies based on environment and mode
check_dependencies() {
    if [ "$SECURECLI_ENV" != "test" ]; then
        # Wait for Chroma vector database
        if [ -n "$CHROMA_HOST" ]; then
            wait_for_service "${CHROMA_HOST:-chroma}" "${CHROMA_PORT:-8000}" "Chroma Vector DB"
        fi
        
        # Wait for Redis cache
        if [ -n "$REDIS_URL" ]; then
            REDIS_HOST=$(echo "$REDIS_URL" | sed -n 's/.*:\/\/\([^:]*\).*/\1/p')
            REDIS_PORT=$(echo "$REDIS_URL" | sed -n 's/.*:\([0-9]*\).*/\1/p')
            wait_for_service "${REDIS_HOST:-redis}" "${REDIS_PORT:-6379}" "Redis Cache"
        fi
    fi
}

# Create necessary directories with proper permissions
setup_directories() {
    log "📁 Creating application directories..."
    mkdir -p /app/workspaces /app/output /app/logs /app/data /app/repos
    
    # Set proper permissions if running as root
    if [ "$(id -u)" -eq 0 ] && id -u securecli >/dev/null 2>&1; then
        chown -R securecli:securecli /app/workspaces /app/output /app/logs /app/data /app/repos
    fi
}

# Validate API keys for LLM services
validate_api_keys() {
    local keys_found=0
    
    if [ -n "$OPENAI_API_KEY" ]; then
        log "✅ OpenAI API key configured"
        keys_found=1
    fi
    
    if [ -n "$ANTHROPIC_API_KEY" ]; then
        log "✅ Anthropic API key configured" 
        keys_found=1
    fi
    
    if [ -n "$AZURE_OPENAI_API_KEY" ]; then
        log "✅ Azure OpenAI API key configured"
        keys_found=1
    fi
    
    if [ $keys_found -eq 0 ]; then
        warn "⚠️  No LLM API keys configured. AI features may not work."
    fi
}

# GitHub-specific mode handlers
handle_github_mode() {
    if [ -z "$SECURECLI_GITHUB_URL" ]; then
        error "❌ SECURECLI_GITHUB_URL must be set for GitHub mode"
        exit 1
    fi
    
    log "🐙 Analyzing GitHub repository: $SECURECLI_GITHUB_URL"
    log "🌿 Branch: $SECURECLI_BRANCH"
    log "🔍 Scan mode: $SECURECLI_SCAN_MODE"
    
    local extra_args=""
    if [ "$SECURECLI_FILE_BY_FILE" = "true" ]; then
        extra_args="$extra_args --file-by-file"
    fi
    
    run_securecli \
        --github-url="$SECURECLI_GITHUB_URL" \
        --branch="$SECURECLI_BRANCH" \
        --scan-mode="$SECURECLI_SCAN_MODE" \
        --non-interactive \
        $extra_args
}

handle_local_mode() {
    if [ -z "$SECURECLI_REPO" ]; then
        error "❌ SECURECLI_REPO must be set for local mode"
        exit 1
    fi
    
    log "📁 Analyzing local repository: $SECURECLI_REPO"
    
    local extra_args=""
    if [ "$SECURECLI_CHANGED_FILES" = "true" ]; then
        extra_args="$extra_args --changed-files"
    fi
    
    run_securecli \
        --repo="$SECURECLI_REPO" \
        --non-interactive \
        $extra_args
}

handle_languages_mode() {
    local target_path="${SECURECLI_REPO:-/workspace}"
    log "🌐 Analyzing languages in: $target_path"
    
    run_securecli \
        --repo="$target_path" \
        --languages
}

handle_ci_mode() {
    log "🔄 Running in CI mode"
    
    local extra_args=""
    if [ "$SECURECLI_CHANGED_FILES" = "true" ]; then
        extra_args="$extra_args --changed-files"
    fi
    
    run_securecli \
        --repo="${SECURECLI_REPO:-/workspace}" \
        --non-interactive \
        --severity-min="${SECURECLI_SEVERITY_MIN:-medium}" \
        $extra_args
}

# Enhanced health check setup
setup_health_check() {
    log "🏥 Setting up comprehensive health check..."
    
    cat > /app/healthcheck.sh << 'EOF'
#!/bin/bash
# Comprehensive health check script

set -e

check_process() {
    if ! pgrep -f "securecli" > /dev/null; then
        echo "❌ SecureCLI process not running"
        return 1
    fi
    echo "✅ SecureCLI process running"
    return 0
}

check_module_import() {
    if ! python3 -c "
import securecli
from securecli.github import GitHubRepositoryAnalyzer
from securecli.languages import language_detector
print('✅ All modules imported successfully')
" 2>/dev/null; then
        echo "❌ SecureCLI module import failed"
        return 1
    fi
    return 0
}

check_chroma() {
    if [ -n "$CHROMA_HOST" ]; then
        if ! curl -sf "http://${CHROMA_HOST}:${CHROMA_PORT:-8000}/api/v1/heartbeat" > /dev/null 2>&1; then
            echo "❌ Chroma connection failed"
            return 1
        fi
        echo "✅ Chroma connection healthy"
    fi
    return 0
}

check_github_integration() {
    if [ -n "$GITHUB_TOKEN" ]; then
        if ! curl -sf -H "Authorization: token $GITHUB_TOKEN" \
             https://api.github.com/user > /dev/null 2>&1; then
            echo "⚠️  GitHub token validation failed"
            return 1
        fi
        echo "✅ GitHub integration healthy"
    fi
    return 0
}

# Run all checks
echo "🏥 Running health checks..."

check_process && \
check_module_import && \
check_chroma && \
check_github_integration

if [ $? -eq 0 ]; then
    echo "✅ SecureCLI is healthy and ready"
    exit 0
else
    echo "❌ Health check failed"
    exit 1
fi
EOF

    chmod +x /app/healthcheck.sh
}

# Main execution logic
main() {
    # Initialize environment
    check_dependencies
    setup_directories
    validate_api_keys
    validate_github_access
    check_security_tools
    validate_language_support
    setup_health_check
    
    # Handle execution mode
    case "$SECURECLI_MODE" in
        "github")
            handle_github_mode
            ;;
        "local")
            handle_local_mode
            ;;
        "languages")
            handle_languages_mode
            ;;
        "ci")
            handle_ci_mode
            ;;
        "interactive"|*)
            log "🚀 Starting interactive mode"
            
            if [ $# -gt 0 ]; then
                info "📋 Executing command: $*"
                exec "$@"
            else
                log "🔧 Starting SecureCLI REPL with GitHub integration..."
                run_securecli ${SECURECLI_REPO:+--repo="$SECURECLI_REPO"}
            fi
            ;;
    esac
    
    # Check exit code and provide helpful output
    local exit_code=$?
    if [ $exit_code -eq 0 ]; then
        log "✅ SecureCLI analysis completed successfully"
        
        if [ -f "$SECURECLI_OUTPUT" ]; then
            log "📄 Analysis report saved to: $SECURECLI_OUTPUT"
            
            if [ "$SECURECLI_MODE" = "ci" ] && [ "$SECURECLI_VERBOSE" = "true" ]; then
                info "📋 Report contents:"
                cat "$SECURECLI_OUTPUT"
            fi
        fi
    else
        error "❌ SecureCLI analysis failed with exit code: $exit_code"
    fi
    
    exit $exit_code
}

# Signal handling
cleanup() {
    log "🛑 Received shutdown signal, cleaning up..."
    # Add any cleanup logic here
    exit 0
}

trap cleanup SIGTERM SIGINT

# Execute main function
main "$@"