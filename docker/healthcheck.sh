#!/bin/bash
# SecureCLI Health Check Script
# Comprehensive health check for containerized deployment

set -e

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Health check status
HEALTHY=0
WARNINGS=0

check_status() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✓ $2${NC}"
    else
        echo -e "${RED}✗ $2${NC}"
        HEALTHY=1
    fi
}

warn_status() {
    echo -e "${YELLOW}⚠ $1${NC}"
    WARNINGS=$((WARNINGS + 1))
}

echo "SecureCLI Health Check"
echo "====================="

# 1. Check if main process is running
echo "Checking application process..."
if pgrep -f "securecli" > /dev/null 2>&1; then
    check_status 0 "SecureCLI process is running"
else
    check_status 1 "SecureCLI process not found"
fi

# 2. Check Python module import
echo "Checking Python module..."
if python3 -c "import securecli" 2>/dev/null; then
    check_status 0 "SecureCLI module can be imported"
else
    check_status 1 "SecureCLI module import failed"
fi

# 3. Check configuration
echo "Checking configuration..."
if [ -f "/app/config.yml" ]; then
    check_status 0 "Configuration file exists"
    
    # Validate configuration
    if python3 -c "
import yaml
try:
    with open('/app/config.yml', 'r') as f:
        yaml.safe_load(f)
    print('Configuration is valid YAML')
except Exception as e:
    print(f'Configuration validation failed: {e}')
    exit(1)
" 2>/dev/null; then
        check_status 0 "Configuration is valid"
    else
        check_status 1 "Configuration validation failed"
    fi
else
    warn_status "Configuration file not found (using defaults)"
fi

# 4. Check essential directories
echo "Checking directories..."
for dir in "/app/workspaces" "/app/output" "/app/logs"; do
    if [ -d "$dir" ] && [ -w "$dir" ]; then
        check_status 0 "Directory $dir exists and is writable"
    else
        check_status 1 "Directory $dir is missing or not writable"
    fi
done

# 5. Check security tools
echo "Checking security tools..."
declare -A tools=(
    ["semgrep"]="Static analysis tool"
    ["gitleaks"]="Secret scanner"
    ["bandit"]="Python security linter"
)

for tool in "${!tools[@]}"; do
    if command -v "$tool" >/dev/null 2>&1; then
        # Check if tool actually works
        if timeout 5 "$tool" --version >/dev/null 2>&1; then
            check_status 0 "${tools[$tool]} ($tool) is available and working"
        else
            warn_status "${tools[$tool]} ($tool) is installed but not responding"
        fi
    else
        warn_status "${tools[$tool]} ($tool) is not available"
    fi
done

# 6. Check external dependencies
echo "Checking external dependencies..."

# Chroma Vector Database
if [ -n "$CHROMA_HOST" ]; then
    if curl -sf "http://${CHROMA_HOST}:${CHROMA_PORT:-8000}/api/v1/heartbeat" >/dev/null 2>&1; then
        check_status 0 "Chroma vector database is accessible"
    else
        check_status 1 "Chroma vector database is not accessible"
    fi
else
    warn_status "Chroma host not configured"
fi

# Redis Cache
if [ -n "$REDIS_URL" ]; then
    REDIS_HOST=$(echo "$REDIS_URL" | sed -n 's/.*:\/\/\([^:]*\).*/\1/p')
    REDIS_PORT=$(echo "$REDIS_URL" | sed -n 's/.*:\([0-9]*\).*/\1/p')
    
    if timeout 3 redis-cli -h "${REDIS_HOST:-redis}" -p "${REDIS_PORT:-6379}" ping >/dev/null 2>&1; then
        check_status 0 "Redis cache is accessible"
    else
        warn_status "Redis cache is not accessible"
    fi
else
    warn_status "Redis URL not configured"
fi

# 7. Check API keys
echo "Checking API configuration..."
api_keys_configured=0

if [ -n "$OPENAI_API_KEY" ]; then
    if [[ "$OPENAI_API_KEY" =~ ^sk-[a-zA-Z0-9]{48}$ ]]; then
        check_status 0 "OpenAI API key is configured and formatted correctly"
        api_keys_configured=1
    else
        warn_status "OpenAI API key is configured but format is unusual"
        api_keys_configured=1
    fi
fi

if [ -n "$ANTHROPIC_API_KEY" ]; then
    check_status 0 "Anthropic API key is configured"
    api_keys_configured=1
fi

if [ -n "$AZURE_OPENAI_API_KEY" ]; then
    check_status 0 "Azure OpenAI API key is configured"
    api_keys_configured=1
fi

if [ $api_keys_configured -eq 0 ]; then
    warn_status "No LLM API keys configured"
fi

# 8. Check disk space
echo "Checking system resources..."
DISK_USAGE=$(df /app | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -lt 90 ]; then
    check_status 0 "Disk usage is acceptable (${DISK_USAGE}%)"
else
    check_status 1 "Disk usage is high (${DISK_USAGE}%)"
fi

# 9. Check memory usage
if command -v free >/dev/null 2>&1; then
    MEMORY_USAGE=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
    if [ "$MEMORY_USAGE" -lt 90 ]; then
        check_status 0 "Memory usage is acceptable (${MEMORY_USAGE}%)"
    else
        warn_status "Memory usage is high (${MEMORY_USAGE}%)"
    fi
else
    warn_status "Cannot check memory usage (free command not available)"
fi

# 10. Test basic functionality
echo "Testing basic functionality..."
if timeout 10 python3 -c "
import securecli
from securecli.config import load_config
try:
    config = load_config()
    print('Basic functionality test passed')
except Exception as e:
    print(f'Basic functionality test failed: {e}')
    exit(1)
" 2>/dev/null; then
    check_status 0 "Basic functionality test passed"
else
    check_status 1 "Basic functionality test failed"
fi

# Summary
echo ""
echo "Health Check Summary"
echo "==================="

if [ $HEALTHY -eq 0 ]; then
    echo -e "${GREEN}✓ All critical checks passed${NC}"
    if [ $WARNINGS -gt 0 ]; then
        echo -e "${YELLOW}⚠ $WARNINGS warning(s) found${NC}"
        exit 0  # Still healthy with warnings
    else
        echo -e "${GREEN}✓ No warnings${NC}"
        exit 0
    fi
else
    echo -e "${RED}✗ Health check failed${NC}"
    echo -e "${YELLOW}⚠ $WARNINGS warning(s) found${NC}"
    exit 1
fi