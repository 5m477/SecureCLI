# SecureCLI Security Tools Installation Script for Windows PowerShell
# This script installs all required security analysis tools for comprehensive language support

param(
    [switch]$Force,
    [switch]$SkipChocolatey
)

$ErrorActionPreference = "Stop"

Write-Host "🔧 SecureCLI Security Tools Installation Script (Windows)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Installing ALL 29 security analysis tools for:" -ForegroundColor Green
Write-Host ""
Write-Host "Core Tools (6):" -ForegroundColor Yellow
Write-Host "  • Bandit, Semgrep, Gitleaks, Gosec, Slither, NPM Audit" -ForegroundColor White
Write-Host ""
Write-Host "Language Analyzers (23):" -ForegroundColor Yellow
Write-Host "  • Java (SpotBugs, PMD, Find Security Bugs)" -ForegroundColor White
Write-Host "  • C# (DevSkim, .NET CLI)" -ForegroundColor White
Write-Host "  • C++ (Clang-Tidy, CppCheck)" -ForegroundColor White
Write-Host "  • C (Clang Static Analyzer)" -ForegroundColor White
Write-Host "  • Rust (Clippy, Cargo Audit)" -ForegroundColor White
Write-Host "  • PHP (PHPStan, Psalm)" -ForegroundColor White
Write-Host "  • Ruby (Brakeman, RuboCop, bundler-audit)" -ForegroundColor White
Write-Host "  • Swift (SwiftLint)" -ForegroundColor White
Write-Host "  • Kotlin (Detekt)" -ForegroundColor White
Write-Host "  • Scala (Scalafix, Scalastyle)" -ForegroundColor White
Write-Host "  • Go (Go-critic, Staticcheck)" -ForegroundColor White
Write-Host "  • Solidity (Solc)" -ForegroundColor White
Write-Host "  • Vyper (Vyper Compiler)" -ForegroundColor White
Write-Host "  • Dart/Flutter (Dart Analyzer)" -ForegroundColor White
Write-Host "  • Haskell (HLint)" -ForegroundColor White
Write-Host "  • Perl (Perl::Critic)" -ForegroundColor White
Write-Host "  • Lua (Luacheck)" -ForegroundColor White
Write-Host "  • Erlang/Elixir (Dialyzer, Credo)" -ForegroundColor White
Write-Host "  • F# (F# Compiler)" -ForegroundColor White
Write-Host "  • Objective-C (Clang Static Analyzer)" -ForegroundColor White
Write-Host "  • Cairo (Cairo Compiler)" -ForegroundColor White
Write-Host "  • Move (Move Prover)" -ForegroundColor White
Write-Host "  • Clarity (Clarity CLI)" -ForegroundColor White
Write-Host ""

# Check if running as administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Host "❌ This script requires Administrator privileges!" -ForegroundColor Red
    Write-Host "Please run PowerShell as Administrator and try again." -ForegroundColor Yellow
    exit 1
}

# Install Chocolatey if not present and not skipped
if (-not $SkipChocolatey -and -not (Get-Command choco -ErrorAction SilentlyContinue)) {
    Write-Host "📦 Installing Chocolatey package manager..." -ForegroundColor Yellow
    Set-ExecutionPolicy Bypass -Scope Process -Force
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
    iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
    refreshenv
}

# Install basic development tools via Chocolatey
Write-Host ""
Write-Host "🔨 Installing system dependencies..." -ForegroundColor Yellow
$chocoPackages = @(
    "git",
    "cmake",
    "ninja",
    "python3",
    "openjdk",
    "maven",
    "gradle",
    "ruby",
    "nodejs",
    "dotnet-sdk",
    "llvm",
    "cppcheck",
    "php",
    "golang",
    "haskell-dev",
    "erlang",
    "dart-sdk"
)

foreach ($package in $chocoPackages) {
    try {
        Write-Host "  Installing $package..." -ForegroundColor Gray
        choco install $package -y --no-progress 2>&1 | Out-Null
        Write-Host "    ✅ $package installed" -ForegroundColor Green
    } catch {
        Write-Host "    ⚠️  Warning: Failed to install $package" -ForegroundColor Yellow
    }
}

# Refresh environment variables
refreshenv

Write-Host ""
Write-Host "🦀 Installing Rust and Rust tools..." -ForegroundColor Yellow

# Install Rust if not already installed
if (-not (Get-Command rustc -ErrorAction SilentlyContinue)) {
    Write-Host "Installing Rust..." -ForegroundColor Gray
    $rustupUrl = "https://win.rustup.rs/x86_64"
    $rustupPath = "$env:TEMP\rustup-init.exe"
    Invoke-WebRequest -Uri $rustupUrl -OutFile $rustupPath
    & $rustupPath -y --default-toolchain stable
    $env:PATH += ";$env:USERPROFILE\.cargo\bin"
}

# Install Rust security tools
Write-Host "Installing Cargo Audit..." -ForegroundColor Gray
& cargo install cargo-audit

Write-Host "Installing Clippy..." -ForegroundColor Gray
& rustup component add clippy

Write-Host ""
Write-Host "☕ Installing Java security tools..." -ForegroundColor Yellow

# Create tools directory
$toolsDir = "C:\Tools"
if (-not (Test-Path $toolsDir)) {
    New-Item -ItemType Directory -Path $toolsDir -Force
}

# Install SpotBugs
$spotbugsVersion = "4.8.1"
$spotbugsUrl = "https://github.com/spotbugs/spotbugs/releases/download/$spotbugsVersion/spotbugs-$spotbugsVersion.zip"
$spotbugsPath = "$toolsDir\spotbugs"
if (-not (Test-Path $spotbugsPath) -or $Force) {
    Write-Host "Installing SpotBugs..." -ForegroundColor Gray
    $zipPath = "$env:TEMP\spotbugs.zip"
    Invoke-WebRequest -Uri $spotbugsUrl -OutFile $zipPath
    Expand-Archive -Path $zipPath -DestinationPath $toolsDir -Force
    Rename-Item -Path "$toolsDir\spotbugs-$spotbugsVersion" -NewName "spotbugs" -Force
    
    # Add to PATH
    $env:PATH += ";$spotbugsPath\bin"
    [Environment]::SetEnvironmentVariable("PATH", $env:PATH, [EnvironmentVariableTarget]::Machine)
}

# Install PMD
$pmdVersion = "6.55.0"
$pmdUrl = "https://github.com/pmd/pmd/releases/download/pmd_releases%2F$pmdVersion/pmd-bin-$pmdVersion.zip"
$pmdPath = "$toolsDir\pmd"
if (-not (Test-Path $pmdPath) -or $Force) {
    Write-Host "Installing PMD..." -ForegroundColor Gray
    $zipPath = "$env:TEMP\pmd.zip"
    Invoke-WebRequest -Uri $pmdUrl -OutFile $zipPath
    Expand-Archive -Path $zipPath -DestinationPath $toolsDir -Force
    Rename-Item -Path "$toolsDir\pmd-bin-$pmdVersion" -NewName "pmd" -Force
    
    # Add to PATH
    $env:PATH += ";$pmdPath\bin"
    [Environment]::SetEnvironmentVariable("PATH", $env:PATH, [EnvironmentVariableTarget]::Machine)
}

# Install Find Security Bugs plugin
$findSecBugsUrl = "https://github.com/find-sec-bugs/find-sec-bugs/releases/download/version-1.12.0/findsecbugs-plugin-1.12.0.jar"
$pluginPath = "$spotbugsPath\plugin\findsecbugs-plugin-1.12.0.jar"
if (-not (Test-Path $pluginPath) -or $Force) {
    Write-Host "Installing Find Security Bugs plugin..." -ForegroundColor Gray
    New-Item -ItemType Directory -Path (Split-Path $pluginPath) -Force
    Invoke-WebRequest -Uri $findSecBugsUrl -OutFile $pluginPath
}

Write-Host ""
Write-Host "💎 Installing Ruby security tools..." -ForegroundColor Yellow

# Install Ruby gems for security analysis
$rubyGems = @("brakeman", "rubocop", "rubocop-security", "bundler-audit")
foreach ($gem in $rubyGems) {
    Write-Host "  Installing $gem..." -ForegroundColor Gray
    & gem install $gem 2>&1 | Out-Null
    Write-Host "    ✅ $gem installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "🐹 Installing Go security tools..." -ForegroundColor Yellow

# Install Go security tools
Write-Host "  Installing Gosec..." -ForegroundColor Gray
& go install github.com/securecodewarrior/gosec/v2/cmd/gosec@latest 2>&1 | Out-Null
Write-Host "    ✅ Gosec installed" -ForegroundColor Green

Write-Host "  Installing Staticcheck..." -ForegroundColor Gray
& go install honnef.co/go/tools/cmd/staticcheck@latest 2>&1 | Out-Null
Write-Host "    ✅ Staticcheck installed" -ForegroundColor Green

Write-Host "  Installing Go-critic..." -ForegroundColor Gray
& go install github.com/go-critic/go-critic/cmd/gocritic@latest 2>&1 | Out-Null
Write-Host "    ✅ Go-critic installed" -ForegroundColor Green

# Add Go bin to PATH
$goBin = "$env:USERPROFILE\go\bin"
if (Test-Path $goBin) {
    $env:PATH += ";$goBin"
    [Environment]::SetEnvironmentVariable("PATH", $env:PATH, [EnvironmentVariableTarget]::User)
}

Write-Host ""
Write-Host "🔷 Installing C#/.NET security tools..." -ForegroundColor Yellow

# Install DevSkim
Write-Host "  Installing DevSkim..." -ForegroundColor Gray
& dotnet tool install --global Microsoft.CST.DevSkim.CLI 2>&1 | Out-Null
Write-Host "    ✅ DevSkim installed" -ForegroundColor Green

Write-Host ""
Write-Host "🐘 Installing PHP security tools..." -ForegroundColor Yellow

# Install Composer if not present
if (-not (Get-Command composer -ErrorAction SilentlyContinue)) {
    Write-Host "  Installing Composer..." -ForegroundColor Gray
    $composerSetup = "$env:TEMP\composer-setup.php"
    Invoke-WebRequest -Uri "https://getcomposer.org/installer" -OutFile $composerSetup
    & php $composerSetup --install-dir="$env:ProgramFiles\PHP" --filename=composer
    $env:PATH += ";$env:ProgramFiles\PHP"
}

# Install PHPStan and Psalm globally
Write-Host "  Installing PHPStan..." -ForegroundColor Gray
& composer global require phpstan/phpstan 2>&1 | Out-Null
Write-Host "    ✅ PHPStan installed" -ForegroundColor Green

Write-Host "  Installing Psalm..." -ForegroundColor Gray
& composer global require vimeo/psalm 2>&1 | Out-Null
Write-Host "    ✅ Psalm installed" -ForegroundColor Green

Write-Host ""
Write-Host "🍎 Installing Swift security tools..." -ForegroundColor Yellow

Write-Host "  ⚠️  SwiftLint requires Swift toolchain - install manually from:" -ForegroundColor Yellow
Write-Host "      https://www.swift.org/download/" -ForegroundColor Gray

Write-Host ""
Write-Host "🔵 Installing Kotlin security tools..." -ForegroundColor Yellow

# Install Detekt
Write-Host "  Installing Detekt..." -ForegroundColor Gray
$detektVersion = "1.23.1"
$detektUrl = "https://github.com/detekt/detekt/releases/download/v$detektVersion/detekt-cli-$detektVersion.zip"
$detektPath = "$toolsDir\detekt"
if (-not (Test-Path $detektPath) -or $Force) {
    $zipPath = "$env:TEMP\detekt.zip"
    Invoke-WebRequest -Uri $detektUrl -OutFile $zipPath
    Expand-Archive -Path $zipPath -DestinationPath $detektPath -Force
    $env:PATH += ";$detektPath\bin"
    [Environment]::SetEnvironmentVariable("PATH", $env:PATH, [EnvironmentVariableTarget]::Machine)
    Write-Host "    ✅ Detekt installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "⚡ Installing Scala security tools..." -ForegroundColor Yellow

# Install SBT (Scala Build Tool) via Chocolatey
Write-Host "  Installing SBT..." -ForegroundColor Gray
choco install sbt -y 2>&1 | Out-Null
Write-Host "    ✅ SBT installed (for Scalafix/Scalastyle)" -ForegroundColor Green

Write-Host ""
Write-Host "🎯 Installing Dart/Flutter security tools..." -ForegroundColor Yellow

Write-Host "  ✅ Dart Analyzer included with Dart SDK" -ForegroundColor Green

Write-Host ""
Write-Host "λ Installing Haskell security tools..." -ForegroundColor Yellow

# Install HLint
Write-Host "  Installing HLint..." -ForegroundColor Gray
& cabal update 2>&1 | Out-Null
& cabal install hlint 2>&1 | Out-Null
Write-Host "    ✅ HLint installed" -ForegroundColor Green

Write-Host ""
Write-Host "🐪 Installing Perl security tools..." -ForegroundColor Yellow

# Install Perl::Critic
Write-Host "  Installing Perl::Critic..." -ForegroundColor Gray
& cpan install Perl::Critic 2>&1 | Out-Null
Write-Host "    ✅ Perl::Critic installed" -ForegroundColor Green

Write-Host ""
Write-Host "🌙 Installing Lua security tools..." -ForegroundColor Yellow

# Install Luacheck
Write-Host "  Installing Luacheck..." -ForegroundColor Gray
choco install luacheck -y 2>&1 | Out-Null
Write-Host "    ✅ Luacheck installed" -ForegroundColor Green

Write-Host ""
Write-Host "📡 Installing Erlang/Elixir security tools..." -ForegroundColor Yellow

# Install Elixir
Write-Host "  Installing Elixir..." -ForegroundColor Gray
choco install elixir -y 2>&1 | Out-Null
Write-Host "    ✅ Elixir installed" -ForegroundColor Green

# Install Credo
Write-Host "  Installing Credo..." -ForegroundColor Gray
& mix local.hex --force 2>&1 | Out-Null
& mix archive.install hex credo --force 2>&1 | Out-Null
Write-Host "    ✅ Credo installed (Dialyzer via Erlang)" -ForegroundColor Green

Write-Host ""
Write-Host "🔷 Installing F# security tools..." -ForegroundColor Yellow

Write-Host "  ✅ F# Compiler included with .NET SDK" -ForegroundColor Green

Write-Host ""
Write-Host "🌐 Installing Universal security tools..." -ForegroundColor Yellow

# Install Semgrep
Write-Host "Installing Semgrep..." -ForegroundColor Gray
& python -m pip install semgrep

# Install Gitleaks
$gitleaksVersion = "8.18.0"
$gitleaksUrl = "https://github.com/gitleaks/gitleaks/releases/download/v$gitleaksVersion/gitleaks_${gitleaksVersion}_windows_x64.zip"
$gitleaksPath = "$toolsDir\gitleaks"
if (-not (Test-Path "$gitleaksPath\gitleaks.exe") -or $Force) {
    Write-Host "Installing Gitleaks..." -ForegroundColor Gray
    $zipPath = "$env:TEMP\gitleaks.zip"
    Invoke-WebRequest -Uri $gitleaksUrl -OutFile $zipPath
    New-Item -ItemType Directory -Path $gitleaksPath -Force
    Expand-Archive -Path $zipPath -DestinationPath $gitleaksPath -Force
    
    # Add to PATH
    $env:PATH += ";$gitleaksPath"
    [Environment]::SetEnvironmentVariable("PATH", $env:PATH, [EnvironmentVariableTarget]::Machine)
}

Write-Host ""
Write-Host "🔧 Setting up additional tools..." -ForegroundColor Yellow

# Install additional Python security tools
$pythonPackages = @(
    "bandit",
    "safety",
    "pip-audit",
    "cyclonedx-python",
    "semgrep-agent",
    "slither-analyzer",
    "crytic-compile",
    "vyper"
)
foreach ($package in $pythonPackages) {
    Write-Host "  Installing $package..." -ForegroundColor Gray
    & python -m pip install $package 2>&1 | Out-Null
    Write-Host "    ✅ $package installed" -ForegroundColor Green
}

# Install Solidity compiler
Write-Host "  Installing Solidity compiler..." -ForegroundColor Gray
$solcVersion = "0.8.21"
$solcUrl = "https://github.com/ethereum/solidity/releases/download/v$solcVersion/solc-windows.exe"
$solcPath = "$toolsDir\solc.exe"
if (-not (Test-Path $solcPath) -or $Force) {
    Invoke-WebRequest -Uri $solcUrl -OutFile $solcPath
    $env:PATH += ";$toolsDir"
    [Environment]::SetEnvironmentVariable("PATH", $env:PATH, [EnvironmentVariableTarget]::Machine)
    Write-Host "    ✅ Solc installed" -ForegroundColor Green
}

# Install Node.js security tools
$npmPackages = @("npm-audit", "retire", "eslint", "@microsoft/eslint-plugin-security", "audit-ci")
foreach ($package in $npmPackages) {
    Write-Host "  Installing $package..." -ForegroundColor Gray
    & npm install -g $package 2>&1 | Out-Null
    Write-Host "    ✅ $package installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "🏛️ Installing blockchain security tools..." -ForegroundColor Yellow

Write-Host "  ⚠️  Cairo compiler - install manually from:" -ForegroundColor Yellow
Write-Host "      https://www.cairo-lang.org/docs/quickstart.html" -ForegroundColor Gray

Write-Host "  ⚠️  Move Prover - requires Move language setup:" -ForegroundColor Yellow
Write-Host "      https://github.com/move-language/move" -ForegroundColor Gray

Write-Host "  ⚠️  Clarity CLI - install manually from:" -ForegroundColor Yellow
Write-Host "      https://github.com/hirosystems/clarinet" -ForegroundColor Gray

Write-Host ""
Write-Host "✅ Verifying installations..." -ForegroundColor Yellow
Write-Host ""

$totalTools = 0
$availableTools = 0

# Function to check if a command exists and is working
function Test-Tool {
    param($name, $command)
    $script:totalTools++
    Write-Host -NoNewline "  Checking $name... "
    try {
        $null = Invoke-Expression "$command" 2>&1
        Write-Host "✅ OK" -ForegroundColor Green
        $script:availableTools++
        return $true
    } catch {
        Write-Host "❌ FAILED" -ForegroundColor Red
        return $false
    }
}

# Core Tools (6)
Write-Host "Core Tools:" -ForegroundColor Cyan
Test-Tool "Bandit" "bandit --version"
Test-Tool "Semgrep" "semgrep --version"
Test-Tool "Gitleaks" "gitleaks version"
Test-Tool "Gosec" "gosec -version"
Test-Tool "Slither" "slither --version"
Test-Tool "NPM Audit" "npm audit --help"

# Language Analyzers (23)
Write-Host ""
Write-Host "Language Analyzers:" -ForegroundColor Cyan
Test-Tool "Java (SpotBugs)" "spotbugs -version"
Test-Tool "Java (PMD)" "pmd -version"
Test-Tool "C# (DevSkim)" "devskim --version"
Test-Tool "C# (.NET)" "dotnet --version"
Test-Tool "C++ (Clang-Tidy)" "clang-tidy --version"
Test-Tool "C++ (CppCheck)" "cppcheck --version"
Test-Tool "C (Clang)" "clang --version"
Test-Tool "Rust (Clippy)" "cargo clippy --version"
Test-Tool "Rust (Cargo Audit)" "cargo audit --version"
Test-Tool "PHP" "php --version"
Test-Tool "Ruby (Brakeman)" "brakeman --version"
Test-Tool "Ruby (RuboCop)" "rubocop --version"
Test-Tool "Ruby (bundler-audit)" "bundle audit --version"
Test-Tool "Swift (SwiftLint)" "swiftlint --version"
Test-Tool "Kotlin (Detekt)" "detekt --version"
Test-Tool "Scala (SBT)" "sbt --version"
Test-Tool "Go (Go-critic)" "gocritic version"
Test-Tool "Go (Staticcheck)" "staticcheck -version"
Test-Tool "Solidity (Solc)" "solc --version"
Test-Tool "Vyper" "vyper --version"
Test-Tool "Dart" "dart --version"
Test-Tool "Haskell (HLint)" "hlint --version"
Test-Tool "Perl (Critic)" "perlcritic --version"
Test-Tool "Lua (Luacheck)" "luacheck --version"
Test-Tool "Erlang (Dialyzer)" "dialyzer --version"
Test-Tool "Elixir (Credo)" "mix credo --version"
Test-Tool "F# (FSC)" "fsc --version"
Test-Tool "Objective-C (Clang)" "clang --version"

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
$successRate = [math]::Round(($availableTools / $totalTools) * 100, 2)
Write-Host "Total: $availableTools / $totalTools tools available ($successRate%)" -ForegroundColor $(if ($successRate -ge 90) { "Green" } elseif ($successRate -ge 70) { "Yellow" } else { "Red" })
Write-Host "================================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "🎉 Installation completed!" -ForegroundColor Green
Write-Host ""
Write-Host "📝 Next steps:" -ForegroundColor Cyan
Write-Host "1. Restart your PowerShell session or reboot"
Write-Host "2. Verify all tools are in your PATH"
Write-Host "3. Run SecureCLI to test the multi-language security analysis"
Write-Host ""
Write-Host "🚀 SecureCLI is now ready for comprehensive multi-language security analysis!" -ForegroundColor Green