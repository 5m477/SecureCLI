"""
Unit tests for SecureCLI security tools
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from pathlib import Path
import tempfile
import json

from src.securecli.tools.semgrep import SemgrepTool
from src.securecli.tools.gitleaks import GitleaksTool
from src.securecli.tools.slither import SlitherTool
from src.securecli.tools.bandit import BanditTool
from src.securecli.tools.gosec import GosecTool
from src.securecli.tools.npm_audit import NPMAuditTool
from src.securecli.schemas.security import Finding, Severity, Category


class TestSemgrepTool:
    """Test cases for SemgrepTool"""
    
    @pytest.fixture
    def semgrep_tool(self):
        """Create a SemgrepTool instance for testing"""
        return SemgrepTool()
    
    def test_semgrep_initialization(self, semgrep_tool):
        """Test SemgrepTool initializes correctly"""
        assert semgrep_tool is not None
        assert semgrep_tool.name == "Semgrep"
        assert "Static analysis" in semgrep_tool.description
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_semgrep_success(self, mock_run, semgrep_tool):
        """Test successful Semgrep execution"""
        # Mock successful semgrep output
        mock_output = {
            "results": [
                {
                    "check_id": "python.django.security.injection.sql.sql-injection-using-db-cursor-execute",
                    "path": "app.py",
                    "start": {"line": 10, "col": 5},
                    "end": {"line": 10, "col": 25},
                    "extra": {
                        "message": "Detected SQL injection vulnerability",
                        "severity": "ERROR",
                        "metadata": {
                            "cwe": ["CWE-89"],
                            "owasp": ["A03:2021 – Injection"]
                        }
                    }
                }
            ]
        }
        
        mock_run.return_value = Mock(
            returncode=0,
            stdout=json.dumps(mock_output),
            stderr=""
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            findings = await semgrep_tool.run(Path(temp_dir))
            
            assert len(findings) == 1
            finding = findings[0]
            assert finding.tool == "Semgrep"
            assert finding.file_path == "app.py"
            assert finding.line_number == 10
            assert finding.severity == Severity.HIGH
            assert finding.category == Category.INJECTION
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_semgrep_no_findings(self, mock_run, semgrep_tool):
        """Test Semgrep with no findings"""
        mock_output = {"results": []}
        
        mock_run.return_value = Mock(
            returncode=0,
            stdout=json.dumps(mock_output),
            stderr=""
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            findings = await semgrep_tool.run(Path(temp_dir))
            assert findings == []
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_semgrep_error(self, mock_run, semgrep_tool):
        """Test Semgrep execution error"""
        mock_run.return_value = Mock(
            returncode=1,
            stdout="",
            stderr="Error: Semgrep failed"
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            findings = await semgrep_tool.run(Path(temp_dir))
            assert findings == []


class TestGitleaksTool:
    """Test cases for GitleaksTool"""
    
    @pytest.fixture
    def gitleaks_tool(self):
        """Create a GitleaksTool instance for testing"""
        return GitleaksTool()
    
    def test_gitleaks_initialization(self, gitleaks_tool):
        """Test GitleaksTool initializes correctly"""
        assert gitleaks_tool is not None
        assert gitleaks_tool.name == "Gitleaks"
        assert "secret" in gitleaks_tool.description.lower()
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_gitleaks_success(self, mock_run, gitleaks_tool):
        """Test successful Gitleaks execution"""
        mock_output = [
            {
                "Description": "AWS Access Key",
                "StartLine": 15,
                "EndLine": 15,
                "StartColumn": 10,
                "EndColumn": 30,
                "Match": "AKIA1234567890ABCDEF",
                "Secret": "AKIA1234567890ABCDEF",
                "File": "config.py",
                "Commit": "abc123",
                "Entropy": 3.5,
                "Author": "test@example.com",
                "Email": "test@example.com",
                "Date": "2024-01-01T10:00:00Z",
                "Message": "Add config",
                "Tags": [],
                "RuleID": "aws-access-token"
            }
        ]
        
        mock_run.return_value = Mock(
            returncode=1,  # Gitleaks returns 1 when secrets found
            stdout=json.dumps(mock_output),
            stderr=""
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            findings = await gitleaks_tool.run(Path(temp_dir))
            
            assert len(findings) == 1
            finding = findings[0]
            assert finding.tool == "Gitleaks"
            assert finding.file_path == "config.py"
            assert finding.line_number == 15
            assert finding.category == Category.SECRETS
            assert "AWS Access Key" in finding.title
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_gitleaks_no_secrets(self, mock_run, gitleaks_tool):
        """Test Gitleaks with no secrets found"""
        mock_run.return_value = Mock(
            returncode=0,  # No secrets found
            stdout="",
            stderr=""
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            findings = await gitleaks_tool.run(Path(temp_dir))
            assert findings == []


class TestSlitherTool:
    """Test cases for SlitherTool"""
    
    @pytest.fixture
    def slither_tool(self):
        """Create a SlitherTool instance for testing"""
        return SlitherTool()
    
    def test_slither_initialization(self, slither_tool):
        """Test SlitherTool initializes correctly"""
        assert slither_tool is not None
        assert slither_tool.name == "Slither"
        assert "Solidity" in slither_tool.description
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_slither_success(self, mock_run, slither_tool):
        """Test successful Slither execution"""
        mock_output = {
            "success": True,
            "error": None,
            "results": {
                "detectors": [
                    {
                        "elements": [
                            {
                                "type": "function",
                                "name": "withdraw",
                                "source_mapping": {
                                    "start": 100,
                                    "length": 50,
                                    "filename_relative": "Contract.sol",
                                    "lines": [10, 11, 12]
                                }
                            }
                        ],
                        "description": "Reentrancy in Contract.withdraw()",
                        "markdown": "Reentrancy vulnerability detected",
                        "id": "reentrancy-eth",
                        "check": "reentrancy-eth",
                        "impact": "High",
                        "confidence": "Medium"
                    }
                ]
            }
        }
        
        mock_run.return_value = Mock(
            returncode=0,
            stdout=json.dumps(mock_output),
            stderr=""
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a dummy Solidity file
            sol_file = Path(temp_dir) / "Contract.sol"
            sol_file.write_text("pragma solidity ^0.8.0; contract Test {}")
            
            findings = await slither_tool.run(Path(temp_dir))
            
            assert len(findings) == 1
            finding = findings[0]
            assert finding.tool == "Slither"
            assert finding.file_path == "Contract.sol"
            assert finding.line_number == 10
            assert finding.severity == Severity.HIGH
            assert "Reentrancy" in finding.title


class TestBanditTool:
    """Test cases for BanditTool"""
    
    @pytest.fixture
    def bandit_tool(self):
        """Create a BanditTool instance for testing"""
        return BanditTool()
    
    def test_bandit_initialization(self, bandit_tool):
        """Test BanditTool initializes correctly"""
        assert bandit_tool is not None
        assert bandit_tool.name == "Bandit"
        assert "Python" in bandit_tool.description
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_bandit_success(self, mock_run, bandit_tool):
        """Test successful Bandit execution"""
        mock_output = {
            "results": [
                {
                    "filename": "app.py",
                    "line_number": 25,
                    "line_range": [25],
                    "col_offset": 4,
                    "test_id": "B101",
                    "test_name": "assert_used",
                    "issue_severity": "LOW",
                    "issue_confidence": "HIGH",
                    "issue_text": "Use of assert detected. The enclosed code will be removed when compiling to optimised byte code.",
                    "code": "assert user.is_authenticated, \"User must be authenticated\""
                }
            ],
            "metrics": {
                "loc": 100,
                "nosec": 0
            }
        }
        
        mock_run.return_value = Mock(
            returncode=0,
            stdout=json.dumps(mock_output),
            stderr=""
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a dummy Python file
            py_file = Path(temp_dir) / "app.py"
            py_file.write_text("print('hello')")
            
            findings = await bandit_tool.run(Path(temp_dir))
            
            assert len(findings) == 1
            finding = findings[0]
            assert finding.tool == "Bandit"
            assert finding.file_path == "app.py"
            assert finding.line_number == 25
            assert finding.severity == Severity.LOW


class TestGosecTool:
    """Test cases for GosecTool"""
    
    @pytest.fixture
    def gosec_tool(self):
        """Create a GosecTool instance for testing"""
        return GosecTool()
    
    def test_gosec_initialization(self, gosec_tool):
        """Test GosecTool initializes correctly"""
        assert gosec_tool is not None
        assert gosec_tool.name == "Gosec"
        assert "Go" in gosec_tool.description
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_gosec_success(self, mock_run, gosec_tool):
        """Test successful Gosec execution"""
        mock_output = {
            "Issues": [
                {
                    "severity": "HIGH",
                    "confidence": "HIGH",
                    "cwe": {
                        "id": "22",
                        "url": "https://cwe.mitre.org/data/definitions/22.html"
                    },
                    "rule_id": "G304",
                    "details": "Potential file inclusion via variable",
                    "file": "main.go",
                    "code": "ioutil.ReadFile(filename)",
                    "line": "15",
                    "column": "10"
                }
            ],
            "Stats": {
                "files": 5,
                "lines": 200,
                "nosec": 0,
                "found": 1
            }
        }
        
        mock_run.return_value = Mock(
            returncode=0,
            stdout=json.dumps(mock_output),
            stderr=""
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a dummy Go file
            go_file = Path(temp_dir) / "main.go"
            go_file.write_text("package main\n\nfunc main() {}")
            
            findings = await gosec_tool.run(Path(temp_dir))
            
            assert len(findings) == 1
            finding = findings[0]
            assert finding.tool == "Gosec"
            assert finding.file_path == "main.go"
            assert finding.line_number == 15
            assert finding.severity == Severity.HIGH


class TestNPMAuditTool:
    """Test cases for NPMAuditTool"""
    
    @pytest.fixture
    def npm_audit_tool(self):
        """Create an NPMAuditTool instance for testing"""
        return NPMAuditTool()
    
    def test_npm_audit_initialization(self, npm_audit_tool):
        """Test NPMAuditTool initializes correctly"""
        assert npm_audit_tool is not None
        assert npm_audit_tool.name == "NPM Audit"
        assert "Node.js" in npm_audit_tool.description
    
    @pytest.mark.asyncio
    @patch('subprocess.run')
    async def test_run_npm_audit_success(self, mock_run, npm_audit_tool):
        """Test successful NPM Audit execution"""
        mock_output = {
            "auditReportVersion": 2,
            "vulnerabilities": {
                "lodash": {
                    "name": "lodash",
                    "severity": "high",
                    "via": [
                        {
                            "source": 1234,
                            "name": "lodash",
                            "dependency": "lodash",
                            "title": "Prototype Pollution in lodash",
                            "url": "https://npmjs.com/advisories/1234",
                            "severity": "high",
                            "cwe": ["CWE-1321"],
                            "cvss": {
                                "score": 7.5,
                                "vectorString": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H"
                            },
                            "range": ">=1.0.0 <4.17.12"
                        }
                    ],
                    "effects": [],
                    "range": "1.0.0 - 4.17.11",
                    "nodes": ["node_modules/lodash"],
                    "fixAvailable": true
                }
            },
            "metadata": {
                "vulnerabilities": {
                    "info": 0,
                    "low": 0,
                    "moderate": 0,
                    "high": 1,
                    "critical": 0,
                    "total": 1
                }
            }
        }
        
        mock_run.return_value = Mock(
            returncode=0,
            stdout=json.dumps(mock_output),
            stderr=""
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a dummy package.json
            package_json = Path(temp_dir) / "package.json"
            package_json.write_text('{"name": "test", "dependencies": {"lodash": "^4.0.0"}}')
            
            findings = await npm_audit_tool.run(Path(temp_dir))
            
            assert len(findings) == 1
            finding = findings[0]
            assert finding.tool == "NPM Audit"
            assert finding.severity == Severity.HIGH
            assert "lodash" in finding.title.lower()
            assert finding.category == Category.VULNERABLE_COMPONENTS


class TestToolIntegration:
    """Integration tests for security tools"""
    
    @pytest.mark.asyncio
    async def test_all_tools_initialize(self):
        """Test that all tools can be initialized"""
        tools = [
            SemgrepTool(),
            GitleaksTool(),
            SlitherTool(),
            BanditTool(),
            GosecTool(),
            NPMAuditTool()
        ]
        
        for tool in tools:
            assert tool is not None
            assert hasattr(tool, 'name')
            assert hasattr(tool, 'description')
            assert hasattr(tool, 'run')
            assert callable(tool.run)
    
    @pytest.mark.asyncio
    async def test_tool_error_handling(self):
        """Test that tools handle errors gracefully"""
        tool = SemgrepTool()
        
        # Test with non-existent path
        findings = await tool.run(Path("/non/existent/path"))
        assert isinstance(findings, list)  # Should return empty list, not crash
    
    def test_finding_creation(self):
        """Test that tools create proper Finding objects"""
        from src.securecli.schemas.security import create_finding
        
        finding = create_finding(
            tool="TestTool",
            rule_id="test-rule",
            title="Test Finding",
            message="Test message",
            file_path="test.py",
            severity=Severity.HIGH,
            category=Category.INJECTION,
            line_number=10
        )
        
        assert finding.tool == "TestTool"
        assert finding.rule_id == "test-rule"
        assert finding.title == "Test Finding"
        assert finding.severity == Severity.HIGH
        assert finding.category == Category.INJECTION
        assert finding.line_number == 10


# Test runner configuration
if __name__ == "__main__":
    pytest.main([__file__, "-v"])