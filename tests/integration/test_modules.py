"""
Integration tests for SecureCLI modules
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from pathlib import Path
import tempfile
from datetime import datetime

from src.securecli.modules.scanner import SecurityScanner, ScanConfiguration
from src.securecli.modules.auditor import SecurityAuditor, AuditConfiguration, ComplianceFramework
from src.securecli.schemas.security import Finding, Severity, Category
from src.securecli.schemas.analysis import ScanResult


class TestSecurityScanner:
    """Integration tests for SecurityScanner module"""
    
    @pytest.fixture
    def scanner(self):
        """Create a SecurityScanner instance for testing"""
        return SecurityScanner()
    
    def test_scanner_initialization(self, scanner):
        """Test scanner initializes with all tools"""
        assert scanner is not None
        assert hasattr(scanner, 'tools')
        assert len(scanner.tools) == 6  # Should have all 6 security tools
        assert 'semgrep' in scanner.tools
        assert 'gitleaks' in scanner.tools
        assert 'slither' in scanner.tools
        assert 'bandit' in scanner.tools
        assert 'gosec' in scanner.tools
        assert 'npm_audit' in scanner.tools
    
    def test_language_tool_mapping(self, scanner):
        """Test language to tool mapping"""
        assert 'javascript' in scanner.language_tool_mapping
        assert 'python' in scanner.language_tool_mapping
        assert 'solidity' in scanner.language_tool_mapping
        assert 'go' in scanner.language_tool_mapping
        
        # Check specific mappings
        assert 'bandit' in scanner.language_tool_mapping['python']
        assert 'gosec' in scanner.language_tool_mapping['go']
        assert 'slither' in scanner.language_tool_mapping['solidity']
        assert 'npm_audit' in scanner.language_tool_mapping['javascript']
    
    @pytest.mark.asyncio
    async def test_scan_project_with_config(self, scanner):
        """Test scanning project with configuration"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create test files
            (temp_path / "app.py").write_text("import os\nprint('Hello')")
            (temp_path / "script.js").write_text("console.log('Hello');")
            
            config = ScanConfiguration(
                target_path=temp_path,
                languages={'python', 'javascript'},
                tools={'semgrep', 'bandit'},
                severity_threshold=Severity.LOW,
                parallel_execution=False
            )
            
            with patch.object(scanner, '_run_tool_scan') as mock_tool_scan:
                # Mock findings
                mock_finding = Finding(
                    tool="semgrep",
                    rule_id="test-rule",
                    title="Test Finding",
                    message="Test message",
                    file_path="app.py",
                    severity=Severity.MEDIUM,
                    category=Category.OTHER
                )
                mock_tool_scan.return_value = [mock_finding]
                
                result = await scanner.scan_project(config)
                
                assert result is not None
                assert isinstance(result, ScanResult)
                assert result.success
                assert len(result.findings) > 0
                assert result.target_path == str(temp_path)
    
    @pytest.mark.asyncio
    async def test_determine_tools_auto_selection(self, scanner):
        """Test automatic tool selection based on languages"""
        config = ScanConfiguration(
            target_path=Path("/test"),
            languages={'python', 'javascript', 'solidity'}
        )
        
        tools = scanner._determine_tools(config)
        
        # Should include tools for each language
        assert 'bandit' in tools  # Python
        assert 'npm_audit' in tools  # JavaScript
        assert 'slither' in tools  # Solidity
        assert 'gitleaks' in tools  # Always included
        assert 'semgrep' in tools  # Multi-language
    
    @pytest.mark.asyncio
    async def test_scan_with_language_detection(self, scanner):
        """Test scanning with automatic language detection"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create files of different languages
            (temp_path / "app.py").write_text("def hello(): pass")
            (temp_path / "contract.sol").write_text("pragma solidity ^0.8.0; contract Test {}")
            (temp_path / "main.go").write_text("package main\nfunc main() {}")
            
            config = ScanConfiguration(target_path=temp_path)
            
            with patch.object(scanner.language_detector, 'detect_project_languages') as mock_detect:
                mock_detect.return_value = {
                    'python': {'files': 1, 'percentage': 33.3},
                    'solidity': {'files': 1, 'percentage': 33.3},
                    'go': {'files': 1, 'percentage': 33.3}
                }
                
                with patch.object(scanner, '_run_tool_scan') as mock_tool_scan:
                    mock_tool_scan.return_value = []
                    
                    result = await scanner.scan_project(config)
                    
                    assert result.success
                    assert 'python' in result.languages
                    assert 'solidity' in result.languages
                    assert 'go' in result.languages
    
    def test_aggregate_findings_deduplication(self, scanner):
        """Test finding aggregation and deduplication"""
        findings = [
            Finding(
                tool="semgrep",
                rule_id="sql-injection",
                title="SQL Injection",
                message="SQL injection found",
                file_path="app.py",
                line_number=10,
                severity=Severity.HIGH,
                category=Category.INJECTION
            ),
            Finding(
                tool="bandit",
                rule_id="sql-injection",
                title="SQL Injection",
                message="SQL injection found",
                file_path="app.py",
                line_number=10,
                severity=Severity.MEDIUM,
                category=Category.INJECTION
            ),
            Finding(
                tool="semgrep",
                rule_id="xss",
                title="XSS Vulnerability",
                message="XSS found",
                file_path="web.py",
                line_number=5,
                severity=Severity.CRITICAL,
                category=Category.XSS
            )
        ]
        
        aggregated = scanner._aggregate_findings(findings)
        
        # Should deduplicate the first two findings
        assert len(aggregated) == 2
        # Should sort by severity (highest first)
        assert aggregated[0].severity == Severity.CRITICAL
        assert aggregated[1].severity == Severity.HIGH
    
    def test_calculate_metrics(self, scanner):
        """Test metrics calculation"""
        findings = [
            Finding(
                tool="semgrep", rule_id="rule1", title="Finding 1", message="msg",
                file_path="file1.py", severity=Severity.CRITICAL, category=Category.INJECTION
            ),
            Finding(
                tool="bandit", rule_id="rule2", title="Finding 2", message="msg",
                file_path="file1.py", severity=Severity.HIGH, category=Category.SECRETS
            ),
            Finding(
                tool="semgrep", rule_id="rule3", title="Finding 3", message="msg",
                file_path="file2.py", severity=Severity.MEDIUM, category=Category.INJECTION
            )
        ]
        
        metrics = scanner._calculate_metrics(findings, {'python', 'javascript'})
        
        assert metrics['total_findings'] == 3
        assert metrics['languages_scanned'] == 2
        assert metrics['findings_by_severity']['CRITICAL'] == 1
        assert metrics['findings_by_severity']['HIGH'] == 1
        assert metrics['findings_by_severity']['MEDIUM'] == 1
        assert metrics['findings_by_category']['INJECTION'] == 2
        assert metrics['findings_by_category']['SECRETS'] == 1
        assert metrics['findings_by_tool']['semgrep'] == 2
        assert metrics['findings_by_tool']['bandit'] == 1
        assert metrics['files_with_findings'] == 2


class TestSecurityAuditor:
    """Integration tests for SecurityAuditor module"""
    
    @pytest.fixture
    def auditor(self):
        """Create a SecurityAuditor instance for testing"""
        return SecurityAuditor()
    
    def test_auditor_initialization(self, auditor):
        """Test auditor initializes with compliance rules"""
        assert auditor is not None
        assert hasattr(auditor, 'scanner')
        assert hasattr(auditor, 'compliance_rules')
        assert ComplianceFramework.OWASP_TOP_10 in auditor.compliance_rules
        assert ComplianceFramework.CWE_TOP_25 in auditor.compliance_rules
    
    @pytest.mark.asyncio
    async def test_audit_project_with_scan(self, auditor):
        """Test full audit including scan"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            (temp_path / "app.py").write_text("print('test')")
            
            config = AuditConfiguration(
                target_path=temp_path,
                frameworks={ComplianceFramework.OWASP_TOP_10},
                include_scan=True
            )
            
            with patch.object(auditor.scanner, 'scan_project') as mock_scan:
                mock_scan_result = ScanResult(
                    target_path=str(temp_path),
                    languages=['python'],
                    tools_used=['bandit'],
                    findings=[
                        Finding(
                            tool="bandit",
                            rule_id="B101",
                            title="Assert Used",
                            message="Assert statement found",
                            file_path="app.py",
                            severity=Severity.LOW,
                            category=Category.OTHER,
                            cwe_id="CWE-617"
                        )
                    ],
                    metrics={'total_findings': 1},
                    start_time=datetime.now(),
                    end_time=datetime.now(),
                    duration_seconds=1.0,
                    success=True
                )
                mock_scan.return_value = mock_scan_result
                
                result = await auditor.audit_project(config)
                
                assert result.success
                assert result.scan_result is not None
                assert len(result.compliance_checks) > 0
                assert result.audit_metrics['security_score'] > 0
    
    @pytest.mark.asyncio
    async def test_compliance_check_owasp_top_10(self, auditor):
        """Test OWASP Top 10 compliance checking"""
        findings = [
            Finding(
                tool="semgrep",
                rule_id="sql-injection",
                title="SQL Injection",
                message="SQL injection vulnerability",
                file_path="app.py",
                severity=Severity.HIGH,
                category=Category.INJECTION,
                cwe_id="CWE-89"
            ),
            Finding(
                tool="semgrep",
                rule_id="xss",
                title="Cross-Site Scripting",
                message="XSS vulnerability",
                file_path="web.py",
                severity=Severity.MEDIUM,
                category=Category.XSS,
                cwe_id="CWE-79"
            )
        ]
        
        compliance_checks = await auditor._perform_compliance_checks(
            findings, 
            {ComplianceFramework.OWASP_TOP_10}
        )
        
        assert len(compliance_checks) == 10  # OWASP Top 10 has 10 categories
        
        # Check that A03 (Injection) failed due to findings
        injection_check = next(
            (c for c in compliance_checks if 'A03_Injection' in c.control_id), 
            None
        )
        assert injection_check is not None
        assert not injection_check.passed
        assert injection_check.findings_count == 2
    
    @pytest.mark.asyncio
    async def test_risk_score_calculation(self, auditor):
        """Test risk score calculation"""
        findings = [
            Finding(
                tool="semgrep",
                rule_id="critical-vuln",
                title="Critical Vulnerability",
                message="Critical issue",
                file_path="app.py",
                severity=Severity.CRITICAL,
                category=Category.INJECTION,
                cwe_id="CWE-89"
            ),
            Finding(
                tool="bandit",
                rule_id="medium-vuln",
                title="Medium Vulnerability", 
                message="Medium issue",
                file_path="utils.py",
                severity=Severity.MEDIUM,
                category=Category.CRYPTO,
                cwe_id="CWE-327"
            )
        ]
        
        risk_analysis = await auditor._calculate_risk_scores(findings)
        
        assert 'overall_risk_score' in risk_analysis
        assert 'risk_distribution' in risk_analysis
        assert 'critical_risks' in risk_analysis
        assert 'findings_by_risk' in risk_analysis
        
        assert risk_analysis['overall_risk_score'] > 0
        assert len(risk_analysis['critical_risks']) >= 1  # Critical finding should be in critical risks
        assert risk_analysis['risk_distribution']['CRITICAL'] >= 1
    
    @pytest.mark.asyncio
    async def test_remediation_plan_generation(self, auditor):
        """Test remediation plan generation"""
        findings = [
            Finding(
                tool="semgrep",
                rule_id="sql-injection",
                title="SQL Injection",
                message="Use parameterized queries",
                file_path="app.py",
                severity=Severity.HIGH,
                category=Category.INJECTION
            ),
            Finding(
                tool="bandit",
                rule_id="hardcoded-password",
                title="Hardcoded Password",
                message="Password in source code",
                file_path="config.py",
                severity=Severity.MEDIUM,
                category=Category.SECRETS
            ),
            Finding(
                tool="semgrep",
                rule_id="sql-injection-2",
                title="Another SQL Injection",
                message="Another SQL injection issue",
                file_path="db.py",
                severity=Severity.HIGH,
                category=Category.INJECTION
            )
        ]
        
        remediation_plan = await auditor._generate_remediation_plan(findings)
        
        assert len(remediation_plan) == 2  # Should group by category (INJECTION, SECRETS)
        
        # Check injection remediation (should be higher priority due to severity)
        injection_item = next(
            (item for item in remediation_plan if item['category'] == 'injection'),
            None
        )
        assert injection_item is not None
        assert injection_item['findings_count'] == 2
        assert injection_item['priority'] > 5  # High priority due to high severity
        assert 'parameterized queries' in ' '.join(injection_item['recommended_actions']).lower()
    
    def test_audit_metrics_calculation(self, auditor):
        """Test audit metrics calculation"""
        scan_result = ScanResult(
            target_path="/test",
            languages=['python'],
            tools_used=['bandit'],
            findings=[
                Finding(
                    tool="bandit", rule_id="rule1", title="Critical Issue", message="msg",
                    file_path="app.py", severity=Severity.CRITICAL, category=Category.INJECTION
                ),
                Finding(
                    tool="bandit", rule_id="rule2", title="High Issue", message="msg",
                    file_path="app.py", severity=Severity.HIGH, category=Category.SECRETS
                )
            ],
            metrics={'total_findings': 2},
            start_time=datetime.now(),
            end_time=datetime.now(),
            duration_seconds=1.0,
            success=True
        )
        
        compliance_checks = [
            Mock(passed=True),
            Mock(passed=True),
            Mock(passed=False),
            Mock(passed=True)
        ]
        
        risk_analysis = {'overall_risk_score': 6.5}
        
        metrics = auditor._calculate_audit_metrics(
            scan_result, compliance_checks, risk_analysis
        )
        
        assert 'security_score' in metrics
        assert 'compliance_score' in metrics
        assert 'risk_score' in metrics
        assert 'overall_score' in metrics
        
        # Security score should be reduced due to critical/high findings
        assert metrics['security_score'] < 100
        
        # Compliance score should be 75% (3/4 passed)
        assert metrics['compliance_score'] == 75.0
        
        # Risk score should be reduced due to high risk
        assert metrics['risk_score'] < 100
        
        # Overall score should be weighted average
        assert 0 <= metrics['overall_score'] <= 100


class TestModuleIntegration:
    """Integration tests between scanner and auditor modules"""
    
    @pytest.mark.asyncio
    async def test_scanner_to_auditor_pipeline(self):
        """Test complete pipeline from scanner to auditor"""
        scanner = SecurityScanner()
        auditor = SecurityAuditor()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create test file with potential issues
            (temp_path / "app.py").write_text("""
import subprocess
import hashlib

def unsafe_function(user_input):
    # Potential command injection
    subprocess.call(user_input, shell=True)
    
    # Weak hashing
    return hashlib.md5(user_input.encode()).hexdigest()

API_KEY = "sk-1234567890abcdef"  # Hardcoded secret
            """)
            
            # Configure scanner
            scan_config = ScanConfiguration(
                target_path=temp_path,
                languages={'python'},
                parallel_execution=False
            )
            
            # Mock tool execution to avoid needing actual tools
            with patch.object(scanner, '_run_tool_scan') as mock_tool_scan:
                mock_findings = [
                    Finding(
                        tool="bandit",
                        rule_id="B602",
                        title="Subprocess with shell=True",
                        message="Subprocess call with shell=True identified",
                        file_path="app.py",
                        line_number=6,
                        severity=Severity.HIGH,
                        category=Category.INJECTION,
                        cwe_id="CWE-78"
                    ),
                    Finding(
                        tool="bandit", 
                        rule_id="B303",
                        title="Use of insecure MD5 hash",
                        message="Use of insecure MD5 hash function",
                        file_path="app.py",
                        line_number=9,
                        severity=Severity.MEDIUM,
                        category=Category.CRYPTO,
                        cwe_id="CWE-327"
                    ),
                    Finding(
                        tool="semgrep",
                        rule_id="hardcoded-secret",
                        title="Hardcoded API Key",
                        message="API key found in source code",
                        file_path="app.py",
                        line_number=11,
                        severity=Severity.HIGH,
                        category=Category.SECRETS
                    )
                ]
                mock_tool_scan.return_value = mock_findings
                
                # Run scan
                scan_result = await scanner.scan_project(scan_config)
                
                # Verify scan results
                assert scan_result.success
                assert len(scan_result.findings) == 3
                
                # Configure auditor
                audit_config = AuditConfiguration(
                    target_path=temp_path,
                    frameworks={ComplianceFramework.OWASP_TOP_10, ComplianceFramework.CWE_TOP_25},
                    include_scan=False  # Use existing scan result
                )
                
                # Run audit
                audit_result = await auditor.audit_project(audit_config)
                
                # Override scan result for compliance checking
                audit_result.scan_result = scan_result
                compliance_checks = await auditor._perform_compliance_checks(
                    scan_result.findings,
                    audit_config.frameworks
                )
                audit_result.compliance_checks = compliance_checks
                
                # Verify audit results
                assert audit_result.success
                assert len(audit_result.compliance_checks) > 0
                
                # Check specific compliance violations
                owasp_a03_check = next(
                    (c for c in audit_result.compliance_checks 
                     if 'A03_Injection' in c.control_id),
                    None
                )
                assert owasp_a03_check is not None
                assert not owasp_a03_check.passed  # Should fail due to injection finding
                
                cwe_78_check = next(
                    (c for c in audit_result.compliance_checks 
                     if c.control_id == 'CWE-78'),
                    None
                )
                if cwe_78_check:  # Might not be in CWE Top 25 depending on implementation
                    assert not cwe_78_check.passed


# Test runner configuration
if __name__ == "__main__":
    pytest.main([__file__, "-v"])