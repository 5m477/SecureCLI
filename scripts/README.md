# SecureCLI Installation Scripts

This directory contains comprehensive installation scripts for setting up all 29 security analysis tools across different operating systems.

## 📋 Overview

SecureCLI supports **29 security analysis tools** across **25+ programming languages**:

### Core Security Tools (6)
- **Bandit** - Python security linter
- **Semgrep** - Universal static analysis
- **Gitleaks** - Secret detection
- **Gosec** - Go security scanner
- **Slither** - Solidity/Smart contract analyzer
- **NPM Audit** - Node.js dependency scanner

### Language Analyzers (23)
1. **Java** - SpotBugs, PMD, Find Security Bugs
2. **C#** - DevSkim, .NET CLI
3. **C++** - Clang-Tidy, CppCheck
4. **C** - Clang Static Analyzer
5. **Rust** - Clippy, Cargo Audit
6. **PHP** - PHPStan, Psalm
7. **Ruby** - Brakeman, RuboCop, bundler-audit
8. **Swift** - SwiftLint
9. **Kotlin** - Detekt
10. **Scala** - Scalafix, Scalastyle
11. **Go** - Go-critic, Staticcheck
12. **Solidity** - Solc compiler
13. **Vyper** - Vyper compiler
14. **Dart/Flutter** - Dart Analyzer
15. **Haskell** - HLint
16. **Perl** - Perl::Critic
17. **Lua** - Luacheck
18. **Erlang/Elixir** - Dialyzer, Credo
19. **F#** - F# Compiler
20. **Objective-C** - Clang Static Analyzer
21. **Cairo** - Cairo Compiler
22. **Move** - Move Prover
23. **Clarity** - Clarity CLI

## 🚀 Quick Start

### Linux/macOS (Bash)

```bash
# Make the script executable
chmod +x scripts/install-all-tools.sh

# Run the installation
sudo ./scripts/install-all-tools.sh

# Or run with specific options
./scripts/install-all-tools.sh --skip-system-deps  # Skip system dependencies
./scripts/install-all-tools.sh --help             # Show help
```

### Windows (PowerShell)

```powershell
# Run PowerShell as Administrator
# Then execute:
Set-ExecutionPolicy Bypass -Scope Process -Force
.\scripts\install-security-tools.ps1

# Or with options:
.\scripts\install-security-tools.ps1 -SkipChocolatey  # Skip Chocolatey installation
.\scripts\install-security-tools.ps1 -Force            # Force reinstall
```

### WSL (Windows Subsystem for Linux)

```bash
# From WSL terminal:
cd /mnt/c/Users/YourUsername/Documents/SecureCLI
chmod +x scripts/install-all-tools.sh
sudo ./scripts/install-all-tools.sh
```

## 📦 Installation Scripts

### `install-all-tools.sh`
**Comprehensive Bash installation script for Linux/macOS/WSL**

Features:
- ✅ OS detection (Debian/Ubuntu, RedHat/Fedora, macOS)
- ✅ Automatic package manager detection (apt/yum/brew)
- ✅ System dependencies installation
- ✅ All 29 security tools
- ✅ Color-coded verification with success rate
- ✅ Detailed error handling

Supported Systems:
- Ubuntu/Debian 20.04+
- RedHat/Fedora/CentOS 8+
- macOS 11+ (with Homebrew)
- WSL2 (Ubuntu/Debian)

### `install-security-tools.ps1`
**Comprehensive PowerShell installation script for Windows**

Features:
- ✅ Administrator privilege checking
- ✅ Chocolatey package manager integration
- ✅ All 29 security tools
- ✅ PATH environment configuration
- ✅ Verification with success rate reporting

Requirements:
- Windows 10/11
- PowerShell 5.1+
- Administrator privileges

## 🔧 Installation Details

### What Gets Installed

#### System Dependencies
- Python 3.8+
- Node.js 16+
- Java/JDK 11+
- Ruby 2.7+
- Go 1.18+
- Rust 1.65+
- PHP 8.0+
- .NET SDK 6.0+
- Various language runtimes (Haskell, Erlang, Elixir, Scala, etc.)

#### Security Tools
All tools are installed globally and added to your PATH:
- Python packages via `pip`
- Node.js packages via `npm`
- Rust tools via `cargo`
- Go tools via `go install`
- Ruby gems via `gem`
- Platform-specific tools via package managers

### Installation Time
- **Full installation**: 30-60 minutes (depending on system and internet speed)
- **Core tools only**: 10-15 minutes
- **Individual language tools**: 2-5 minutes each

## ⚙️ Configuration

### Environment Variables
The scripts automatically configure:
- `PATH` - Adds all tool binaries
- `CARGO_HOME` - Rust tools location
- `GOPATH` - Go tools location
- `GEM_HOME` - Ruby gems location

### Verification
After installation, verify all tools are available:

```bash
# Linux/macOS
./scripts/install-all-tools.sh --verify-only

# Windows
.\scripts\install-security-tools.ps1
# (verification runs automatically)
```

## 🐛 Troubleshooting

### Common Issues

#### Linux: Permission Denied
```bash
# Make script executable
chmod +x scripts/install-all-tools.sh

# Run with sudo for system-wide installation
sudo ./scripts/install-all-tools.sh
```

#### Windows: Execution Policy Error
```powershell
# Temporarily bypass execution policy
Set-ExecutionPolicy Bypass -Scope Process -Force

# Or set for current user
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Tool Not Found After Installation
```bash
# Linux/macOS: Reload shell configuration
source ~/.bashrc  # or ~/.zshrc

# Windows: Restart PowerShell or run
refreshenv
```

#### Specific Tool Failures

**Rust Tools (Clippy/Cargo Audit)**
```bash
# Ensure cargo is in PATH
export PATH="$HOME/.cargo/bin:$PATH"

# Reinstall
rustup update
cargo install cargo-audit
```

**Go Tools (Gosec/Staticcheck)**
```bash
# Ensure GOPATH/bin is in PATH
export PATH="$HOME/go/bin:$PATH"

# Reinstall
go install github.com/securecodewarrior/gosec/v2/cmd/gosec@latest
```

**PHP Tools (PHPStan/Psalm)**
```bash
# Install via Composer globally
composer global require phpstan/phpstan
composer global require vimeo/psalm

# Add to PATH
export PATH="$HOME/.composer/vendor/bin:$PATH"
```

### Partial Installations

If some tools fail to install:
1. Check the error messages in the output
2. Install missing dependencies manually
3. Re-run the installation script
4. Use `--skip-system-deps` flag to skip system packages

## 🔄 Updates

To update all tools:

```bash
# Linux/macOS
./scripts/install-all-tools.sh --force  # Reinstall all

# Windows
.\scripts\install-security-tools.ps1 -Force
```

Individual tool updates:
```bash
# Python tools
pip install --upgrade bandit semgrep slither-analyzer

# Node.js tools
npm update -g

# Rust tools
cargo install --force cargo-audit
rustup update

# Go tools
go install github.com/securecodewarrior/gosec/v2/cmd/gosec@latest
```

## 📊 Verification Report

After installation, you'll see a report like:

```
================================================
Core Tools:
  ✅ Bandit ... OK
  ✅ Semgrep ... OK
  ✅ Gitleaks ... OK
  ✅ Gosec ... OK
  ✅ Slither ... OK
  ✅ NPM Audit ... OK

Language Analyzers:
  ✅ Java (SpotBugs) ... OK
  ✅ C# (DevSkim) ... OK
  ✅ Rust (Clippy) ... OK
  ... (all 23 analyzers)

================================================
Total: 29/29 tools available (100%)
================================================
```

## 🎯 Minimal Installation

For a minimal setup with just core tools:

```bash
# Install only essential tools
pip install bandit semgrep slither-analyzer
npm install -g npm-audit
go install github.com/securecodewarrior/gosec/v2/cmd/gosec@latest

# Download Gitleaks
# See: https://github.com/gitleaks/gitleaks/releases
```

## 📚 Additional Resources

- [SecureCLI Documentation](../README.md)
- [Usage Guide](../USAGE.md)
- [Architecture](../ARCHITECTURE.md)
- [Tool-specific documentation in docs/](../docs/)

## 🤝 Contributing

To add a new security tool:
1. Update the installation script for your platform
2. Add verification check
3. Update this README
4. Submit a pull request

## 📝 License

See [LICENSE](../LICENSE) for details.

## ⚠️ Platform-Specific Notes

### macOS
- Requires Homebrew package manager
- Some tools require Xcode Command Line Tools: `xcode-select --install`
- M1/M2 Macs: Some tools may need Rosetta 2

### Windows
- Requires Administrator privileges
- Chocolatey is installed automatically
- Some tools (Swift, Cairo) require manual installation
- WSL2 recommended for best compatibility

### Linux
- Works on Debian/Ubuntu and RedHat/Fedora families
- Requires sudo access for system packages
- Some exotic tools may need additional repositories

---

**Questions or Issues?** Open an issue on GitHub or check the [troubleshooting section](#-troubleshooting).
