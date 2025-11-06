"""
Pytest Configuration and Test Setup
"""

import pytest
import asyncio
import os
import sys
from pathlib import Path

# Add src to Python path for imports
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

# Test configuration
pytest_plugins = ["pytest_asyncio"]

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def mock_config():
    """Provide mock configuration for tests"""
    return {
        'llm': {
            'provider': 'mock',
            'model': 'test-model',
            'api_key': 'test-key'
        },
        'tools': {
            'enabled': ['semgrep', 'gitleaks', 'bandit', 'slither'],
            'semgrep': {'rules': ['auto']},
            'gitleaks': {'config': 'default'},
            'bandit': {'confidence': 'medium'},
            'slither': {'detectors': 'all'}
        },
        'github': {
            'token': 'test-github-token'
        },
        'rag': {
            'enabled': True,
            'vector_store': 'chroma',
            'embeddings': 'openai'
        },
        'analysis': {
            'profiles': ['web2', 'web3'],
            'parallel_tools': True,
            'timeout': 300
        }
    }

@pytest.fixture
def test_workspace(tmp_path):
    """Create a test workspace with sample files"""
    workspace = tmp_path / "test_workspace"
    workspace.mkdir()
    
    # Create sample files for different languages
    (workspace / "frontend").mkdir()
    (workspace / "frontend" / "app.js").write_text("""
const express = require('express');
const app = express();

app.get('/user/:id', (req, res) => {
    const id = req.params.id;
    const query = "SELECT * FROM users WHERE id = " + id; // Potential SQL injection
    res.json({id: id});
});
""")
    
    (workspace / "frontend" / "App.tsx").write_text("""
import React from 'react';

interface Props {
    data: any; // Using any type is risky
}

const App: React.FC<Props> = ({ data }) => {
    return <div dangerouslySetInnerHTML={{__html: data}} />; // XSS risk
};

export default App;
""")
    
    (workspace / "backend").mkdir()
    (workspace / "backend" / "server.py").write_text("""
import os
import pickle
from flask import Flask, request

app = Flask(__name__)

@app.route('/upload', methods=['POST'])
def upload():
    data = request.get_data()
    # Unsafe deserialization
    obj = pickle.loads(data)
    return str(obj)

@app.route('/file')
def get_file():
    filename = request.args.get('name')
    # Path traversal vulnerability
    with open(f"/files/{filename}", 'r') as f:
        return f.read()
""")
    
    (workspace / "contracts").mkdir()
    (workspace / "contracts" / "Token.sol").write_text("""
pragma solidity ^0.8.0;

contract Token {
    mapping(address => uint256) public balances;
    
    function withdraw() public {
        uint256 amount = balances[msg.sender];
        // Reentrancy vulnerability
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success);
        balances[msg.sender] = 0;
    }
    
    function transfer(address to, uint256 amount) public {
        // Integer overflow/underflow (in older Solidity)
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
}
""")
    
    (workspace / "contracts" / "Vault.vy").write_text("""
# @version ^0.3.0

balances: HashMap[address, uint256]

@external
def withdraw():
    amount: uint256 = self.balances[msg.sender]
    # Similar reentrancy issue
    raw_call(msg.sender, b"", value=amount)
    self.balances[msg.sender] = 0

@external  
def deposit():
    self.balances[msg.sender] += msg.value
""")
    
    (workspace / "infrastructure").mkdir()
    (workspace / "Dockerfile").write_text("""
FROM node:16
USER root
RUN apt-get update && apt-get install -y sudo
COPY . /app
WORKDIR /app
RUN npm install
EXPOSE 3000
CMD ["npm", "start"]
""")
    
    (workspace / "docker-compose.yml").write_text("""
version: '3.8'
services:
  app:
    build: .
    ports:
      - "3000:3000"
    environment:
      - DATABASE_PASSWORD=admin123
      - API_KEY=secret_key_here
    volumes:
      - /:/host_root
""")
    
    (workspace / "terraform" / "main.tf").mkdir(parents=True)
    (workspace / "terraform" / "main.tf").write_text("""
resource "aws_instance" "web" {
  ami           = "ami-12345678"
  instance_type = "t2.micro"
  
  # Security group allowing all traffic
  vpc_security_group_ids = [aws_security_group.allow_all.id]
}

resource "aws_security_group" "allow_all" {
  name = "allow_all"
  
  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_s3_bucket" "data" {
  bucket = "my-data-bucket"
  # No encryption or versioning
}
""")
    
    # Configuration files
    (workspace / "package.json").write_text("""
{
  "name": "test-app",
  "version": "1.0.0",
  "dependencies": {
    "express": "4.16.0",
    "lodash": "4.17.0"
  }
}
""")
    
    (workspace / "requirements.txt").write_text("""
flask==1.0.0
requests==2.20.0
pyyaml==5.1
django==2.0.0
""")
    
    return workspace

# Test markers
pytest.mark.unit = pytest.mark.unit
pytest.mark.integration = pytest.mark.integration
pytest.mark.e2e = pytest.mark.e2e
pytest.mark.slow = pytest.mark.slow

# Environment setup for tests
def pytest_configure(config):
    """Configure pytest environment"""
    # Set test environment variables
    os.environ['SECURECLI_ENV'] = 'test'
    os.environ['SECURECLI_DEBUG'] = 'true'
    os.environ['PYTHONPATH'] = str(src_path)
    
    # Configure test markers
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "e2e: End-to-end tests")
    config.addinivalue_line("markers", "slow: Slow running tests")
    config.addinivalue_line("markers", "github: Tests requiring GitHub access")
    config.addinivalue_line("markers", "docker: Tests requiring Docker")

def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on file paths"""
    for item in items:
        # Add markers based on test file location
        if "test_github" in str(item.fspath):
            item.add_marker(pytest.mark.github)
        if "test_docker" in str(item.fspath):
            item.add_marker(pytest.mark.docker)
        if "test_integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        if "test_e2e" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)

# Async test helpers
@pytest.fixture
def async_mock():
    """Create async mock for testing"""
    from unittest.mock import AsyncMock
    return AsyncMock

# Skip conditions
def skip_if_no_github_token():
    """Skip test if no GitHub token available"""
    return pytest.mark.skipif(
        not os.getenv('GITHUB_TOKEN'),
        reason="GITHUB_TOKEN not available"
    )

def skip_if_no_docker():
    """Skip test if Docker not available"""
    import shutil
    return pytest.mark.skipif(
        not shutil.which('docker'),
        reason="Docker not available"
    )

# Test utilities
def create_mock_finding(
    id="test-1",
    title="Test Finding",
    severity="High",
    file="/test/file.py",
    line_number=1,
    category="test"
):
    """Create a mock finding for testing"""
    from securecli.schemas.findings import Finding
    
    return Finding(
        id=id,
        title=title,
        description=f"Test description for {title}",
        severity=severity,
        confidence_score=85,
        file=file,
        line_number=line_number,
        category=category,
        tool_evidence={"tool": "test", "rule": "test-rule"}
    )