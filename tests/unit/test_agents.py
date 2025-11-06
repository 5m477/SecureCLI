"""
Unit tests for SecureCLI agents
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from pathlib import Path
from datetime import datetime

from src.securecli.agents.base import BaseSecurityAgent
from src.securecli.agents.scanner import SecurityScannerAgent
from src.securecli.agents.auditor import SecurityAuditorAgent
from src.securecli.agents.refactor import SecurityRefactorAgent
from src.securecli.agents.reporter import SecurityReporterAgent
from src.securecli.schemas.security import Finding, Severity, Category
from src.securecli.schemas.analysis import ScanResult


class TestBaseSecurityAgent:
    """Test cases for BaseSecurityAgent"""
    
    @pytest.fixture
    def base_agent(self):
        """Create a base agent instance for testing"""
        return BaseSecurityAgent()
    
    def test_agent_initialization(self, base_agent):
        """Test agent initializes correctly"""
        assert base_agent is not None
        assert hasattr(base_agent, 'name')
        assert hasattr(base_agent, 'description')
    
    @pytest.mark.asyncio
    async def test_run_method_exists(self, base_agent):
        """Test that run method exists and is callable"""
        assert hasattr(base_agent, 'run')
        assert callable(base_agent.run)
        
        # Should return empty result for base agent
        result = await base_agent.run("test query")
        assert result is not None


class TestSecurityScannerAgent:
    """Test cases for SecurityScannerAgent"""
    
    @pytest.fixture
    def scanner_agent(self):
        """Create a scanner agent instance for testing"""
        return SecurityScannerAgent()
    
    def test_scanner_initialization(self, scanner_agent):
        """Test scanner agent initializes correctly"""
        assert scanner_agent is not None
        assert scanner_agent.name == "Security Scanner"
        assert "comprehensive security scanning" in scanner_agent.description.lower()
    
    @pytest.mark.asyncio
    async def test_scan_code_snippet(self, scanner_agent):
        """Test scanning a code snippet"""
        code = """
        import subprocess
        user_input = input("Enter command: ")
        subprocess.call(user_input, shell=True)
        """
        
        result = await scanner_agent.scan_code(code, language="python")
        assert result is not None
        assert isinstance(result, list)
    
    @pytest.mark.asyncio
    @patch('src.securecli.modules.scanner.SecurityScanner')
    async def test_scan_project(self, mock_scanner, scanner_agent):
        """Test scanning a project"""
        # Mock scanner
        mock_scanner_instance = Mock()
        mock_scanner.return_value = mock_scanner_instance
        
        # Mock scan result
        mock_findings = [
            Finding(
                tool="test",
                rule_id="test-rule",
                title="Test Finding",
                message="Test message",
                file_path="test.py",
                severity=Severity.HIGH,
                category=Category.INJECTION
            )
        ]
        
        mock_result = ScanResult(
            target_path="/test/path",
            languages=["python"],
            tools_used=["semgrep"],
            findings=mock_findings,
            metrics={"total_findings": 1},
            start_time=datetime.now(),
            end_time=datetime.now(),
            duration_seconds=1.0,
            success=True
        )
        
        mock_scanner_instance.scan_project = AsyncMock(return_value=mock_result)
        
        # Test scan
        result = await scanner_agent.scan_project(Path("/test/path"))
        
        assert result is not None
        assert result.success
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.HIGH


class TestSecurityAuditorAgent:
    """Test cases for SecurityAuditorAgent"""
    
    @pytest.fixture
    def auditor_agent(self):
        """Create an auditor agent instance for testing"""
        return SecurityAuditorAgent()
    
    def test_auditor_initialization(self, auditor_agent):
        """Test auditor agent initializes correctly"""
        assert auditor_agent is not None
        assert auditor_agent.name == "Security Auditor"
        assert "compliance" in auditor_agent.description.lower()
    
    @pytest.mark.asyncio
    async def test_audit_findings(self, auditor_agent):
        """Test auditing security findings"""
        findings = [
            Finding(
                tool="semgrep",
                rule_id="sql-injection",
                title="SQL Injection",
                message="Potential SQL injection vulnerability",
                file_path="app.py",
                severity=Severity.HIGH,
                category=Category.INJECTION
            ),
            Finding(
                tool="bandit",
                rule_id="hardcoded-password",
                title="Hardcoded Password",
                message="Hardcoded password found",
                file_path="config.py",
                severity=Severity.MEDIUM,
                category=Category.SECRETS
            )
        ]
        
        result = await auditor_agent.audit_findings(findings)
        assert result is not None
        assert isinstance(result, dict)
        assert "risk_score" in result
        assert "compliance_status" in result


class TestSecurityRefactorAgent:
    """Test cases for SecurityRefactorAgent"""
    
    @pytest.fixture
    def refactor_agent(self):
        """Create a refactor agent instance for testing"""
        return SecurityRefactorAgent()
    
    def test_refactor_initialization(self, refactor_agent):
        """Test refactor agent initializes correctly"""
        assert refactor_agent is not None
        assert refactor_agent.name == "Security Refactor"
        assert "fix security issues" in refactor_agent.description.lower()
    
    @pytest.mark.asyncio
    async def test_suggest_fix(self, refactor_agent):
        """Test suggesting fixes for security issues"""
        finding = Finding(
            tool="semgrep",
            rule_id="sql-injection",
            title="SQL Injection",
            message="Use parameterized queries",
            file_path="app.py",
            line_number=42,
            severity=Severity.HIGH,
            category=Category.INJECTION,
            code_snippet="cursor.execute(f'SELECT * FROM users WHERE id = {user_id}')"
        )
        
        fix_suggestion = await refactor_agent.suggest_fix(finding)
        assert fix_suggestion is not None
        assert isinstance(fix_suggestion, dict)
        assert "original_code" in fix_suggestion
        assert "fixed_code" in fix_suggestion
        assert "explanation" in fix_suggestion
    
    @pytest.mark.asyncio
    async def test_generate_secure_code(self, refactor_agent):
        """Test generating secure code alternatives"""
        vulnerable_code = """
        password = "admin123"
        query = f"SELECT * FROM users WHERE name = '{username}'"
        """
        
        secure_code = await refactor_agent.generate_secure_code(
            vulnerable_code, 
            language="python"
        )
        
        assert secure_code is not None
        assert isinstance(secure_code, str)
        assert "admin123" not in secure_code  # Should remove hardcoded password


class TestSecurityReporterAgent:
    """Test cases for SecurityReporterAgent"""
    
    @pytest.fixture
    def reporter_agent(self):
        """Create a reporter agent instance for testing"""
        return SecurityReporterAgent()
    
    def test_reporter_initialization(self, reporter_agent):
        """Test reporter agent initializes correctly"""
        assert reporter_agent is not None
        assert reporter_agent.name == "Security Reporter"
        assert "comprehensive reports" in reporter_agent.description.lower()
    
    @pytest.mark.asyncio
    async def test_generate_executive_summary(self, reporter_agent):
        """Test generating executive summary"""
        findings = [
            Finding(
                tool="semgrep",
                rule_id="sql-injection",
                title="SQL Injection",
                message="Critical security vulnerability",
                file_path="app.py",
                severity=Severity.CRITICAL,
                category=Category.INJECTION
            ),
            Finding(
                tool="bandit",
                rule_id="weak-crypto",
                title="Weak Cryptography",
                message="Using weak encryption",
                file_path="crypto.py",
                severity=Severity.HIGH,
                category=Category.CRYPTO
            )
        ]
        
        summary = await reporter_agent.generate_executive_summary(findings)
        assert summary is not None
        assert isinstance(summary, str)
        assert len(summary) > 100  # Should be substantial
        assert "critical" in summary.lower()
        assert "2" in summary  # Should mention number of findings
    
    @pytest.mark.asyncio
    async def test_generate_detailed_report(self, reporter_agent):
        """Test generating detailed security report"""
        scan_result = ScanResult(
            target_path="/test/project",
            languages=["python", "javascript"],
            tools_used=["semgrep", "bandit"],
            findings=[
                Finding(
                    tool="semgrep",
                    rule_id="xss",
                    title="Cross-Site Scripting",
                    message="Potential XSS vulnerability",
                    file_path="web.py",
                    severity=Severity.HIGH,
                    category=Category.XSS
                )
            ],
            metrics={"total_findings": 1, "critical": 0, "high": 1},
            start_time=datetime.now(),
            end_time=datetime.now(),
            duration_seconds=30.0,
            success=True
        )
        
        report = await reporter_agent.generate_detailed_report(scan_result)
        assert report is not None
        assert isinstance(report, dict)
        assert "executive_summary" in report
        assert "findings_analysis" in report
        assert "recommendations" in report
        assert "technical_details" in report


class TestAgentIntegration:
    """Integration tests for agent interactions"""
    
    @pytest.mark.asyncio
    async def test_scanner_to_auditor_workflow(self):
        """Test workflow from scanner to auditor"""
        scanner = SecurityScannerAgent()
        auditor = SecurityAuditorAgent()
        
        # Create mock findings
        findings = [
            Finding(
                tool="test",
                rule_id="test-rule",
                title="Test Vulnerability",
                message="Test message",
                file_path="test.py",
                severity=Severity.MEDIUM,
                category=Category.INJECTION
            )
        ]
        
        # Audit the findings
        audit_result = await auditor.audit_findings(findings)
        
        assert audit_result is not None
        assert "risk_score" in audit_result
    
    @pytest.mark.asyncio
    async def test_full_agent_pipeline(self):
        """Test complete pipeline: scan -> audit -> refactor -> report"""
        scanner = SecurityScannerAgent()
        auditor = SecurityAuditorAgent()
        refactor = SecurityRefactorAgent()
        reporter = SecurityReporterAgent()
        
        # Mock finding
        finding = Finding(
            tool="test",
            rule_id="hardcoded-secret",
            title="Hardcoded Secret",
            message="API key found in code",
            file_path="config.py",
            line_number=10,
            severity=Severity.HIGH,
            category=Category.SECRETS,
            code_snippet='API_KEY = "sk-1234567890abcdef"'
        )
        
        # Test each stage
        audit_result = await auditor.audit_findings([finding])
        assert audit_result is not None
        
        fix_suggestion = await refactor.suggest_fix(finding)
        assert fix_suggestion is not None
        
        summary = await reporter.generate_executive_summary([finding])
        assert summary is not None
        assert len(summary) > 50


# Test runner configuration
if __name__ == "__main__":
    pytest.main([__file__, "-v"])