# ==============================================================================
# SecureCLI - AI-Powered Security Analysis Tool
# Multi-stage Docker build for development, production, and CI/CD
# ==============================================================================

# ==============================================================================
# Stage 1: Security Tools Base - Install all security scanning tools
# ==============================================================================
FROM python:3.11-slim-bullseye AS security-tools

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    wget \
    gnupg \
    build-essential \
    libssl-dev \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js 18 for JavaScript/TypeScript analysis
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# Install Go 1.21 for Go analysis
RUN wget -qO- https://golang.org/dl/go1.21.5.linux-amd64.tar.gz | tar -C /usr/local -xzf -
ENV PATH="/usr/local/go/bin:${PATH}"

# Install Python security tools
RUN pip install --no-cache-dir \
    semgrep==1.45.0 \
    bandit[toml]==1.7.5 \
    safety==3.0.1 \
    slither-analyzer==0.10.0

# Install Gitleaks for secret detection
ARG GITLEAKS_VERSION=8.18.0
RUN wget -qO- "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz" | \
    tar -C /usr/local/bin -xzf - gitleaks

# Install Gosec for Go security analysis
RUN go install github.com/securecodewarrior/gosec/v2/cmd/gosec@latest

# Install JavaScript/TypeScript security tools
RUN npm install -g \
    eslint@8.57.0 \
    npm@latest \
    yarn@latest

# ==============================================================================
# Stage 2: Builder - Build Python package
# ==============================================================================
FROM python:3.11-slim-bullseye AS builder

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# Install build dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

# Copy dependency files and build
COPY pyproject.toml README.md LICENSE ./
COPY src/ ./src/

# Build wheel package
RUN pip install --no-cache-dir build && \
    python -m build --wheel

# ==============================================================================
# Stage 3: Production - Minimal runtime image
# ==============================================================================
FROM python:3.11-slim-bullseye AS production

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/usr/local/go/bin:/root/go/bin:$PATH" \
    SECURECLI_ENV=production

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js for runtime
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd --gid 1000 securecli && \
    useradd --uid 1000 --gid securecli --shell /bin/bash --create-home securecli

# Create application directories
RUN mkdir -p /app /app/workspaces /app/output /app/logs /app/data && \
    chown -R securecli:securecli /app

WORKDIR /app

# Copy security tools from security-tools stage
COPY --from=security-tools /usr/local/bin/semgrep /usr/local/bin/
COPY --from=security-tools /usr/local/bin/bandit /usr/local/bin/
COPY --from=security-tools /usr/local/bin/safety /usr/local/bin/
COPY --from=security-tools /usr/local/bin/slither /usr/local/bin/
COPY --from=security-tools /usr/local/bin/gitleaks /usr/local/bin/
COPY --from=security-tools /usr/local/go/bin/go /usr/local/go/bin/
COPY --from=security-tools /root/go/bin/gosec /usr/local/bin/
COPY --from=security-tools /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages/

# Copy built wheel and install
COPY --from=builder /build/dist/*.whl ./
RUN pip install --no-cache-dir *.whl && rm *.whl

# Copy configuration and scripts
COPY config.default.yml ./config.yml
COPY docker/entrypoint.sh docker/healthcheck.sh ./
RUN chmod +x entrypoint.sh healthcheck.sh

# Create volumes
VOLUME ["/app/workspaces", "/app/output", "/app/logs", "/app/data"]

# Switch to non-root user
USER securecli

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD ["./healthcheck.sh"]

# Entrypoint
ENTRYPOINT ["./entrypoint.sh"]
CMD ["securecli", "--help"]

# ==============================================================================
# Stage 4: Development - Development environment with source code
# ==============================================================================
FROM production AS development

USER root

# Install development tools
RUN apt-get update && apt-get install -y \
    vim \
    nano \
    htop \
    procps \
    less \
    man \
    && rm -rf /var/lib/apt/lists/*

# Install development Python packages
RUN pip install --no-cache-dir \
    ipython \
    pytest \
    pytest-asyncio \
    pytest-cov \
    pytest-mock \
    black \
    isort \
    flake8 \
    mypy \
    pre-commit

# Copy source code and tests for development
COPY --chown=securecli:securecli src/ ./src/
COPY --chown=securecli:securecli tests/ ./tests/
COPY --chown=securecli:securecli pyproject.toml ./

# Install in editable mode
RUN pip install -e .

USER securecli

# Override command for interactive development
CMD ["bash"]

# ==============================================================================
# Stage 5: CI - CI/CD testing environment
# ==============================================================================
FROM production AS ci

USER root

# Install CI/CD testing tools
RUN pip install --no-cache-dir \
    pytest \
    pytest-asyncio \
    pytest-cov \
    pytest-xdist \
    pytest-mock \
    coverage[toml] \
    bandit[toml] \
    safety

# Copy test files and configuration
COPY --chown=securecli:securecli tests/ ./tests/
COPY --chown=securecli:securecli pyproject.toml ./
COPY --chown=securecli:securecli src/ ./src/

# Install in editable mode for testing
RUN pip install -e .

USER securecli

# Default CI command
CMD ["pytest", "--cov=securecli", "--cov-report=xml", "--cov-report=html", "--cov-report=term-missing", "-v"]

# ==============================================================================
# Metadata Labels
# ==============================================================================
LABEL maintainer="SecureCLI Team"
LABEL version="1.0.0"
LABEL description="AI-Powered Security Analysis Tool with Universal Language Support"
LABEL org.opencontainers.image.title="SecureCLI"
LABEL org.opencontainers.image.description="AI-Powered Security Analysis CLI with GitHub Integration"
LABEL org.opencontainers.image.version="1.0.0"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.source="https://github.com/securecli/securecli"