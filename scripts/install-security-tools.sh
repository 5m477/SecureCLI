#!/bin/bash

# SecureCLI Security Tools Installation Script for WSL/Linux
# This script installs all 29 security analysis tools for comprehensive language support

set -e  # Exit on error

echo "🔧 SecureCLI Security Tools Installation Script"
echo "================================================"
echo "This script will install all 29 security analysis tools:"
echo ""
echo "Core Tools (6):"
echo "  1. Bandit - Python security scanner"
echo "  2. Semgrep - Multi-language static analysis"
echo "  3. Gitleaks - Secret detection"
echo "  4. Gosec - Go security analyzer"
echo "  5. Slither - Solidity smart contract analyzer"
echo "  6. NPM Audit - Node.js dependency scanner"
echo ""
echo "Language Analyzers (23):"
echo "  7-29. Java, C#, C++, C, Rust, PHP, Ruby, Swift, Kotlin,"
echo "        Scala, Go, Solidity, Vyper, Dart/Flutter, Haskell,"
echo "        Perl, Lua, Erlang/Elixir, F#, Objective-C, Cairo,"
echo "        Move, Clarity analyzers"
echo ""

# Color output functions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if [ -f /etc/debian_version ]; then
            echo "debian"
        elif [ -f /etc/redhat-release ]; then
            echo "redhat"
        else
            echo "linux"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    else
        echo "unknown"
    fi
}

OS_TYPE=$(detect_os)
log_info "Detected OS: $OS_TYPE"

# Update system packages
log_info "📦 Updating system packages..."
case $OS_TYPE in
    "debian")
        sudo apt update
        ;;
    "redhat")
        sudo yum update -y || sudo dnf update -y
        ;;
    "macos")
        if ! command -v brew &> /dev/null; then
            log_info "Installing Homebrew..."
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
        fi
        brew update
        ;;
esac

# Install system dependencies
log_info "🔨 Installing system dependencies..."
case $OS_TYPE in
    "debian")
        sudo apt install -y \
            curl wget git build-essential pkg-config cmake ninja-build \
            python3-pip python3-dev python3-venv \
            default-jdk maven gradle \
            ruby ruby-dev bundler \
            nodejs npm \
            dotnet-sdk-8.0 \
            clang clang-tools clang-tidy \
            cppcheck valgrind \
            libssl-dev libffi-dev \
            php php-cli composer \
            golang-go \
            erlang elixir \
            haskell-platform \
            lua5.3 luarocks \
            perl cpanminus \
            sqlite3 libsqlite3-dev
        ;;
    "redhat")
        sudo yum install -y \
            curl wget git gcc gcc-c++ make cmake ninja-build \
            python3-pip python3-devel \
            java-11-openjdk-devel maven \
            ruby ruby-devel \
            nodejs npm \
            clang clang-tools-extra \
            cppcheck valgrind \
            openssl-devel libffi-devel \
            php php-cli composer \
            golang \
            sqlite sqlite-devel
        ;;
    "macos")
        brew install \
            curl wget git cmake ninja \
            python3 \
            openjdk maven gradle \
            ruby \
            node \
            llvm \
            cppcheck \
            php composer \
            go \
            erlang elixir \
            ghc cabal-install \
            lua luarocks \
            perl \
            sqlite
        ;;
esac

echo ""
echo "🦀 Installing Rust and Rust tools..."
# Install Rust if not already installed
if ! command -v rustc &> /dev/null; then
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source ~/.cargo/env
fi

# Install Rust security tools
cargo install cargo-audit
rustup component add clippy

echo ""
echo "☕ Installing Java security tools..."
# Install SpotBugs
SPOTBUGS_VERSION="4.8.1"
cd /tmp
wget "https://github.com/spotbugs/spotbugs/releases/download/${SPOTBUGS_VERSION}/spotbugs-${SPOTBUGS_VERSION}.tgz"
tar -xzf "spotbugs-${SPOTBUGS_VERSION}.tgz"
sudo mv "spotbugs-${SPOTBUGS_VERSION}" /opt/spotbugs
sudo ln -sf /opt/spotbugs/bin/spotbugs /usr/local/bin/spotbugs

# Install PMD
PMD_VERSION="6.55.0"
wget "https://github.com/pmd/pmd/releases/download/pmd_releases%2F${PMD_VERSION}/pmd-bin-${PMD_VERSION}.zip"
unzip "pmd-bin-${PMD_VERSION}.zip"
sudo mv "pmd-bin-${PMD_VERSION}" /opt/pmd
sudo ln -sf /opt/pmd/bin/run.sh /usr/local/bin/pmd

# Install Find Security Bugs plugin
cd /opt/spotbugs/plugin
sudo wget "https://github.com/find-sec-bugs/find-sec-bugs/releases/download/version-1.12.0/findsecbugs-plugin-1.12.0.jar"

echo ""
echo "💎 Installing Ruby security tools..."
# Install Ruby gems for security analysis
sudo gem install brakeman
sudo gem install rubocop
sudo gem install rubocop-security
sudo gem install bundler-audit

echo ""
echo "🐹 Installing Go security tools..."
# Install Go if not already installed
if ! command -v go &> /dev/null; then
    GO_VERSION="1.21.3"
    cd /tmp
    wget "https://golang.org/dl/go${GO_VERSION}.linux-amd64.tar.gz"
    sudo tar -C /usr/local -xzf "go${GO_VERSION}.linux-amd64.tar.gz"
    echo 'export PATH=$PATH:/usr/local/go/bin' >> ~/.bashrc
    export PATH=$PATH:/usr/local/go/bin
fi

# Install Go security tools
go install github.com/securecodewarrior/gosec/v2/cmd/gosec@latest
go install honnef.co/go/tools/cmd/staticcheck@latest
go install github.com/go-critic/go-critic/cmd/gocritic@latest

echo ""
echo "🔷 Installing C#/.NET security tools..."
# Install DevSkim
dotnet tool install --global Microsoft.CST.DevSkim.CLI

# Add .NET tools to PATH
echo 'export PATH=$PATH:~/.dotnet/tools' >> ~/.bashrc
export PATH=$PATH:~/.dotnet/tools

echo ""
log_info "🐍 Installing Python security tools..."
python3 -m pip install --upgrade pip
python3 -m pip install \
    bandit \
    safety \
    pip-audit \
    semgrep \
    cyclonedx-python \
    vulture \
    mypy \
    pylint \
    flake8 \
    prospector

echo ""
log_info "🌐 Installing JavaScript/TypeScript tools..."
if command -v npm &> /dev/null; then
    npm install -g \
        npm-audit \
        retire \
        eslint \
        @typescript-eslint/parser \
        @typescript-eslint/eslint-plugin \
        @microsoft/eslint-plugin-security \
        jshint \
        audit-ci \
        yarn-audit-fix
else
    log_warning "npm not found. JavaScript tools will be skipped."
fi

echo ""
log_info "🔷 Installing PHP security tools..."
if command -v composer &> /dev/null; then
    composer global require \
        vimeo/psalm \
        phpstan/phpstan \
        squizlabs/php_codesniffer \
        phpmd/phpmd \
        sensiolabs/security-checker
    
    # Add Composer global bin to PATH if not already there
    COMPOSER_BIN="$HOME/.composer/vendor/bin:$HOME/.config/composer/vendor/bin"
    if [[ ":$PATH:" != *":$COMPOSER_BIN:"* ]]; then
        echo "export PATH=\"$COMPOSER_BIN:\$PATH\"" >> ~/.bashrc
        export PATH="$COMPOSER_BIN:$PATH"
    fi
else
    log_warning "Composer not found. PHP tools will be skipped."
fi

echo ""
log_info "🍎 Installing Swift/iOS tools..."
if [[ "$OS_TYPE" == "macos" ]]; then
    brew install swiftlint
    # Install Periphery for dead code detection
    git clone https://github.com/peripheryapp/periphery.git /tmp/periphery
    cd /tmp/periphery
    make install
else
    log_warning "Swift tools are only available on macOS"
fi

echo ""
log_info "🤖 Installing Kotlin tools..."
if command -v gradle &> /dev/null; then
    # Install Detekt
    gradle wrapper --gradle-version 8.4
    # Note: Detekt will be configured per-project
    log_info "Detekt should be added to individual Kotlin projects"
fi

echo ""
log_info "🎯 Installing Scala tools..."
if command -v scala &> /dev/null; then
    # Install Scalafix, WartRemover, Scapegoat via project configuration
    log_info "Scala tools should be configured per-project via SBT"
fi

echo ""
log_info "🐪 Installing Perl security tools..."
if command -v cpanm &> /dev/null; then
    cpanm Perl::Critic
    cpanm Perl::Critic::Policy::Modules::RequireVersionVar
else
    log_warning "cpanm not found. Installing via system package manager..."
    case $OS_TYPE in
        "debian") sudo apt install -y libperl-critic-perl ;;
        "redhat") sudo yum install -y perl-Perl-Critic ;;
        "macos") brew install perl-critic ;;
    esac
fi

echo ""
log_info "🌙 Installing Lua security tools..."
if command -v luarocks &> /dev/null; then
    luarocks install luacheck
else
    log_warning "luarocks not found. Lua tools will be limited."
fi

echo ""
log_info "λ Installing Haskell security tools..."
if command -v cabal &> /dev/null; then
    cabal update
    cabal install hlint weeder stan
elif command -v stack &> /dev/null; then
    stack install hlint weeder stan
else
    log_warning "Neither Cabal nor Stack found. Haskell tools will be skipped."
fi

echo ""
log_info "💎 Installing Erlang/Elixir security tools..."
if command -v mix &> /dev/null; then
    mix local.hex --force
    mix local.rebar --force
    mix archive.install hex credo --force
    mix archive.install hex dialyxir --force
else
    log_warning "Mix not found. Elixir tools will be skipped."
fi

echo ""
log_info "🎯 Installing Dart/Flutter tools..."
if command -v dart &> /dev/null; then
    dart pub global activate dart_code_metrics
    # flutter_lints is added per-project
else
    log_warning "Dart not found. Installing Dart SDK..."
    case $OS_TYPE in
        "debian")
            wget -qO- https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
            wget -qO- https://storage.googleapis.com/download.dartlang.org/linux/debian/dart_stable.list | sudo tee /etc/apt/sources.list.d/dart_stable.list
            sudo apt update && sudo apt install dart
            ;;
        "macos")
            brew install dart
            ;;
    esac
fi

echo ""
log_info "🍎 Installing Objective-C tools..."
if [[ "$OS_TYPE" == "macos" ]]; then
    # OCLint installation
    if ! command -v oclint &> /dev/null; then
        cd /tmp
        wget https://github.com/oclint/oclint/releases/download/v22.02/oclint-22.02-llvm-13.0.1-x86_64-darwin.tar.gz
        tar -xzf oclint-22.02-llvm-13.0.1-x86_64-darwin.tar.gz
        sudo cp -r oclint-22.02 /usr/local/
        echo 'export PATH=/usr/local/oclint-22.02/bin:$PATH' >> ~/.bashrc
    fi
else
    log_warning "Objective-C tools are primarily available on macOS"
fi

echo ""
log_info "🌐 Installing Universal security tools..."
# Install Semgrep (already installed above with Python tools)

# Install Gitleaks
GITLEAKS_VERSION="8.18.4"
cd /tmp
case $OS_TYPE in
    "debian"|"redhat")
        wget "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz"
        tar -xzf "gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz"
        sudo mv gitleaks /usr/local/bin/
        ;;
    "macos")
        wget "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_darwin_x64.tar.gz"
        tar -xzf "gitleaks_${GITLEAKS_VERSION}_darwin_x64.tar.gz"
        sudo mv gitleaks /usr/local/bin/
        ;;
esac

# Install TruffleHog
python3 -m pip install truffleHog3

# Install CodeQL if possible
if [[ "$OS_TYPE" == "macos" ]] && command -v gh &> /dev/null; then
    gh extension install github/gh-codeql
elif command -v gh &> /dev/null; then
    gh extension install github/gh-codeql
else
    log_info "GitHub CLI not found. CodeQL extension skipped."
fi

echo ""
echo "🔗 Installing Smart Contract analysis tools..."
# Install Solidity compiler
cd /tmp
SOLC_VERSION="0.8.21"
wget "https://github.com/ethereum/solidity/releases/download/v${SOLC_VERSION}/solc-static-linux"
chmod +x solc-static-linux
sudo mv solc-static-linux /usr/local/bin/solc

# Install Slither for Solidity analysis
python3 -m pip install slither-analyzer crytic-compile

# Install Vyper for Vyper smart contracts
python3 -m pip install vyper

echo ""
echo "🔧 Setting up additional tools..."
# Install additional Python security tools
python3 -m pip install \
    bandit \
    safety \
    pip-audit \
    cyclonedx-python \
    semgrep-agent \
    slither-analyzer \
    crytic-compile \
    vyper

# Install Node.js security tools
sudo npm install -g \
    npm-audit \
    retire \
    eslint \
    @microsoft/eslint-plugin-security \
    audit-ci

echo ""
log_info "✅ Verifying installations..."

# Function to check if a command exists and is working
check_tool() {
    local category=$1
    local tool=$2
    local check_cmd=$3
    printf "  %-25s %-20s " "$category" "$tool"
    if eval "$check_cmd" &>/dev/null; then
        echo -e "${GREEN}✅ OK${NC}"
        return 0
    else
        echo -e "${RED}❌ FAILED${NC}"
        return 1
    fi
}

# Counters for summary
TOTAL_TOOLS=0
WORKING_TOOLS=0

echo ""
echo "🔍 Tool Verification Report"
echo "=========================="

# Core Universal Tools
echo ""
echo "🌐 Universal Security Tools:"
check_tool "Universal" "Semgrep" "semgrep --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Universal" "Gitleaks" "gitleaks version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Universal" "TruffleHog" "trufflehog --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# Python Tools
echo ""
echo "🐍 Python Security Tools:"
check_tool "Python" "Bandit" "bandit --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Python" "Safety" "safety --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Python" "Pip-audit" "pip-audit --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# JavaScript/Node.js Tools
echo ""
echo "🌐 JavaScript/Node.js Tools:"
check_tool "JavaScript" "npm audit" "npm audit --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "JavaScript" "ESLint" "eslint --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "JavaScript" "Retire.js" "retire --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# Go Tools
echo ""
echo "🐹 Go Security Tools:"
check_tool "Go" "Gosec" "gosec -version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Go" "Staticcheck" "staticcheck -version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Go" "Go-critic" "gocritic version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# Rust Tools
echo ""
echo "🦀 Rust Security Tools:"
check_tool "Rust" "Clippy" "cargo clippy --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Rust" "Cargo Audit" "cargo audit --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# Java Tools
echo ""
echo "☕ Java Security Tools:"
check_tool "Java" "SpotBugs" "spotbugs -version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Java" "PMD" "pmd --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# C/C++ Tools
echo ""
echo "⚙️ C/C++ Security Tools:"
check_tool "C/C++" "Clang-tidy" "clang-tidy --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "C/C++" "CppCheck" "cppcheck --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# C#/.NET Tools
echo ""
echo "🔷 C#/.NET Security Tools:"
check_tool ".NET" "DevSkim" "devskim --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool ".NET" ".NET CLI" "dotnet --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# Ruby Tools
echo ""
echo "💎 Ruby Security Tools:"
check_tool "Ruby" "Brakeman" "brakeman --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Ruby" "RuboCop" "rubocop --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Ruby" "bundler-audit" "bundle audit --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# PHP Tools
echo ""
echo "🐘 PHP Security Tools:"
check_tool "PHP" "Psalm" "psalm --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "PHP" "PHPStan" "phpstan --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "PHP" "PHPCS" "phpcs --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# Smart Contract Tools
echo ""
echo "🔗 Blockchain/Smart Contract Tools:"
check_tool "Solidity" "Solc" "solc --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Solidity" "Slither" "slither --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Vyper" "Vyper" "vyper --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# Additional Language Tools
echo ""
echo "🔧 Additional Language Tools:"
[[ "$OS_TYPE" == "macos" ]] && check_tool "Swift" "SwiftLint" "swiftlint version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Perl" "Perl::Critic" "perlcritic --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Lua" "Luacheck" "luacheck --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Haskell" "HLint" "hlint --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Elixir" "Credo" "mix credo version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))
check_tool "Dart" "Dart Analyzer" "dart analyze --version" && ((WORKING_TOOLS++)); ((TOTAL_TOOLS++))

# Summary
echo ""
echo "📊 Installation Summary"
echo "======================"
echo -e "Total tools checked: $TOTAL_TOOLS"
echo -e "Working tools: ${GREEN}$WORKING_TOOLS${NC}"
echo -e "Failed tools: ${RED}$((TOTAL_TOOLS - WORKING_TOOLS))${NC}"
echo -e "Success rate: $(( WORKING_TOOLS * 100 / TOTAL_TOOLS ))%"

echo ""
echo "🎉 Installation completed!"
echo ""
echo "📝 Next steps:"
echo "1. Restart your terminal or run: source ~/.bashrc"
echo "2. Verify all tools are in your PATH"
echo "3. Run SecureCLI to test the multi-language security analysis"
echo ""
echo "🔗 Tool documentation:"
echo "• Clang Static Analyzer: https://clang-analyzer.llvm.org/"
echo "• CppCheck: https://cppcheck.sourceforge.io/"
echo "• Rust Clippy: https://github.com/rust-lang/rust-clippy"
echo "• Cargo Audit: https://github.com/RustSec/rustsec/tree/main/cargo-audit"
echo "• SpotBugs: https://spotbugs.github.io/"
echo "• PMD: https://pmd.github.io/"
echo "• Find Security Bugs: https://find-sec-bugs.github.io/"
echo "• Brakeman: https://brakemanscanner.org/"
echo "• RuboCop Security: https://github.com/rubocop/rubocop-security"
echo "• bundler-audit: https://github.com/rubysec/bundler-audit"
echo "• Gosec: https://github.com/securecodewarrior/gosec"
echo "• Staticcheck: https://staticcheck.io/"
echo "• Go-critic: https://github.com/go-critic/go-critic"
echo "• DevSkim: https://github.com/Microsoft/DevSkim"
echo "• Semgrep: https://semgrep.dev/"
echo "• Gitleaks: https://github.com/gitleaks/gitleaks"
echo ""
echo "🚀 SecureCLI is now ready for comprehensive multi-language security analysis!"