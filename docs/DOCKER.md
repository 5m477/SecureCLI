# Docker Deployment Guide

This guide covers Docker deployment for SecureCLI in development, production, and CI/CD environments.

## Table of Contents

- [Quick Start](#quick-start)
- [Build Stages](#build-stages)
- [Deployment Profiles](#deployment-profiles)
- [Configuration](#configuration)
- [Examples](#examples)
- [Monitoring](#monitoring)

---

## Quick Start

### Prerequisites

- Docker 20.10+ and Docker Compose 2.0+
- API Keys (OPENAI_API_KEY or ANTHROPIC_API_KEY)
- 4GB+ RAM recommended

### Basic Deployment

```bash
# Clone repository
git clone https://github.com/your-org/SecureCLI.git
cd SecureCLI

# Set environment variables
export OPENAI_API_KEY="your-api-key"

# Start with dependencies (Chroma + Redis)
docker-compose up -d chroma redis

# Build and run production container
docker-compose --profile prod up -d securecli
```

---

## Build Stages

The Dockerfile uses multi-stage builds for optimal image size and security:

### 1. Security Tools Stage
Installs all security scanning tools:
- Python: Semgrep, Bandit, Safety, Slither
- Go: Gosec
- JavaScript: ESLint, npm audit
- Secrets: Gitleaks

### 2. Builder Stage
Builds the Python wheel package from source.

### 3. Production Stage (Default)
Minimal runtime image with:
- Python 3.11 slim
- Security tools from stage 1
- Built application from stage 2
- Non-root user (securecli:securecli)
- Health checks enabled

### 4. Development Stage
Development environment with:
- All production features
- Source code mounted
- Development tools (pytest, black, flake8)
- Interactive shell access

### 5. CI Stage
CI/CD testing environment with:
- Test runners (pytest, coverage)
- Report generation
- Minimal test artifacts

---

## Deployment Profiles

Docker Compose uses profiles to manage different environments:

### Production Profile

```bash
docker-compose --profile prod up -d
```

**Includes:**
- SecureCLI application
- Chroma vector database
- Redis cache
- Prometheus monitoring
- Grafana dashboards

**Features:**
- Health checks enabled
- Auto-restart on failure
- Resource limits enforced
- Production logging

### Development Profile

```bash
docker-compose --profile dev up
```

**Includes:**
- SecureCLI dev container
- Chroma database
- Redis cache
- Source code mounted (hot reload)

**Features:**
- Interactive shell access
- Debug logging enabled
- No restart policy
- Volume mounts for code changes

### CI/CD Profile

```bash
docker-compose --profile ci up --abort-on-container-exit
```

**Includes:**
- Test runner container
- No dependencies (unit tests)

**Features:**
- Runs tests and exits
- Coverage reports generated
- Suitable for pipelines

---

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```bash
# AI Configuration
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key

# Environment
SECURECLI_ENV=production
SECURECLI_LOG_LEVEL=INFO

# Database URLs
CHROMA_HOST=chroma
REDIS_URL=redis://redis:6379

# Monitoring (production only)
GRAFANA_PASSWORD=secure-password
```

### Volume Mounts

```yaml
volumes:
  - ./workspaces:/app/workspaces    # Scan targets
  - ./output:/app/output            # Reports and results
  - ./logs:/app/logs                # Application logs
  - ./config.yml:/app/config.yml    # Custom configuration
```

### Custom Configuration

Mount a custom config file:

```bash
docker run -v $(pwd)/my-config.yml:/app/config.yml securecli
```

---

## Examples

### Example 1: Production Deployment

```bash
# 1. Create production environment file
cat > .env << EOF
SECURECLI_ENV=production
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
SECURECLI_LOG_LEVEL=INFO
GRAFANA_PASSWORD=admin123
EOF

# 2. Start all services
docker-compose --profile prod up -d

# 3. Verify services
docker-compose ps

# 4. View logs
docker-compose logs -f securecli

# 5. Access Grafana
open http://localhost:3000
```

### Example 2: Development Workflow

```bash
# 1. Start development environment
docker-compose --profile dev up

# 2. Access interactive shell (in another terminal)
docker exec -it securecli-dev bash

# 3. Run commands inside container
securecli
scan quick /app/workspaces/myproject
analyze /app/workspaces/myproject

# 4. Stop when done
docker-compose --profile dev down
```

### Example 3: CI/CD Pipeline

```bash
# GitHub Actions example
- name: Run Security Tests
  run: |
    docker-compose --profile ci up --abort-on-container-exit
    
- name: Upload Coverage
  uses: codecov/codecov-action@v3
  with:
    files: ./coverage.xml
```

### Example 4: Standalone Production Container

```bash
# Build production image
docker build -t securecli:latest --target production .

# Run with mounted workspace
docker run -it --rm \
  -e OPENAI_API_KEY=$OPENAI_API_KEY \
  -v $(pwd)/myproject:/app/workspaces/myproject \
  -v $(pwd)/output:/app/output \
  securecli:latest \
  securecli analyze /app/workspaces/myproject
```

### Example 5: Development with Custom Port

```bash
# Override default ports
docker-compose --profile dev \
  -e "REDIS_PORT=6380" \
  -e "CHROMA_PORT=8001" \
  up
```

---

## Monitoring

### Production Monitoring Stack

When using `--profile prod`, you get:

#### Prometheus (Port 9090)
- Metrics collection
- Alert manager
- Service health monitoring

#### Grafana (Port 3000)
- Pre-configured dashboards
- Security scan metrics
- Performance monitoring
- Default credentials: admin/admin (change in .env)

### Health Checks

All services include health checks:

```bash
# Check service health
docker inspect securecli --format='{{.State.Health.Status}}'

# View health check logs
docker inspect securecli --format='{{json .State.Health}}' | jq
```

### Accessing Monitoring

```bash
# Prometheus
open http://localhost:9090

# Grafana
open http://localhost:3000

# Chroma Admin
open http://localhost:8000
```

---

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs securecli

# Check health
docker-compose ps

# Restart services
docker-compose restart securecli
```

### Database Connection Issues

```bash
# Verify Chroma is running
docker-compose logs chroma

# Verify Redis is running
docker-compose logs redis

# Test connectivity from app container
docker exec securecli curl http://chroma:8000/api/v1/heartbeat
docker exec securecli redis-cli -h redis ping
```

### Permission Issues

```bash
# Ensure output directories exist and are writable
mkdir -p output logs workspaces
chmod 755 output logs workspaces

# Or fix ownership
sudo chown -R 1000:1000 output logs workspaces
```

### Memory Issues

```bash
# Check resource usage
docker stats

# Increase Docker memory limit in Docker Desktop
# Or add resource limits to docker-compose.yml
```

---

## Advanced Configuration

### Resource Limits

Edit `docker-compose.yml` to add resource constraints:

```yaml
services:
  securecli:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

### Custom Networks

```yaml
networks:
  securecli-network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.20.0.0/16
          gateway: 172.20.0.1
```

### Persistent Volumes

```yaml
volumes:
  chroma_data:
    driver: local
    driver_opts:
      type: none
      device: /path/to/storage
      o: bind
```

---

## Security Best Practices

1. **Never commit `.env` files** - Use `.env.example` as template
2. **Use secrets management** - Docker secrets or external vaults
3. **Run as non-root** - Already configured (uid=1000)
4. **Update regularly** - Rebuild images to get security patches
5. **Scan images** - Use `docker scan securecli:latest`
6. **Limit network exposure** - Only expose required ports
7. **Use TLS/SSL** - For production deployments

---

## CI/CD Integration

### GitHub Actions

```yaml
name: Docker Build and Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Build Docker image
        run: docker build -t securecli:test --target ci .
      
      - name: Run tests
        run: |
          docker run --rm securecli:test \
            pytest --cov=securecli --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

### GitLab CI

```yaml
docker-build:
  stage: build
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA

docker-test:
  stage: test
  script:
    - docker-compose --profile ci up --abort-on-container-exit
```

### Jenkins Pipeline

```groovy
pipeline {
    agent any
    
    stages {
        stage('Build') {
            steps {
                sh 'docker build -t securecli:${BUILD_NUMBER} .'
            }
        }
        
        stage('Test') {
            steps {
                sh 'docker-compose --profile ci up --abort-on-container-exit'
            }
        }
        
        stage('Deploy') {
            when { branch 'main' }
            steps {
                sh 'docker-compose --profile prod up -d'
            }
        }
    }
}
```

---

## Cleanup

```bash
# Stop all services
docker-compose --profile prod down

# Remove volumes (WARNING: deletes data)
docker-compose --profile prod down -v

# Remove images
docker rmi securecli:latest

# Full cleanup
docker system prune -a --volumes
```

---

## Support

For issues or questions:
- GitHub Issues: https://github.com/your-org/SecureCLI/issues
- Documentation: https://github.com/your-org/SecureCLI/docs
- Email: support@securecli.com
