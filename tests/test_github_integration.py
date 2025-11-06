"""
Comprehensive Test Suite for SecureCLI
Tests for GitHub integration and universal language support
"""

import pytest
import asyncio
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock
from typing import Dict, Any, List

from securecli.github.analyzer import GitHubRepositoryAnalyzer, parse_github_url, validate_github_url
from securecli.languages.detector import (
    UniversalLanguageDetector, 
    detect_file_language, 
    analyze_project_languages,
    LanguageCategory
)
from securecli.modules import create_analysis_engine
from securecli.schemas.findings import Finding


class TestGitHubIntegration:
    """Test GitHub repository analysis functionality"""
    
    @pytest.fixture
    def github_analyzer(self):
        """Create GitHub analyzer instance"""
        config = {
            'github.token': 'test_token',
            'llm.provider': 'mock',
            'tools.enabled': ['semgrep', 'gitleaks']
        }
        return GitHubRepositoryAnalyzer(config)
    
    @pytest.fixture
    def mock_repo_content(self):
        """Mock repository content for testing"""
        return {
            'package.json': '{"name": "test", "dependencies": {"express": "^4.18.0"}}',
            'app.js': 'const express = require("express");\napp.get("/", (req, res) => res.send("Hello"));',
            'contract.sol': 'pragma solidity ^0.8.0;\ncontract Test { uint256 public value; }',
            'main.py': 'import os\ndef get_data():\n    return os.system("ls")',
            'README.md': '# Test Repository\nThis is a test repository.'
        }
    
    def test_parse_github_url_valid(self):
        """Test parsing valid GitHub URLs"""
        url = "https://github.com/owner/repo"
        result = parse_github_url(url)
        
        assert result['owner'] == 'owner'
        assert result['repo'] == 'repo'
        assert result['branch'] == 'main'
    
    def test_parse_github_url_with_git_suffix(self):
        """Test parsing GitHub URLs with .git suffix"""
        url = "https://github.com/owner/repo.git"
        result = parse_github_url(url)
        
        assert result['owner'] == 'owner'
        assert result['repo'] == 'repo'
    
    def test_parse_github_url_invalid(self):
        """Test parsing invalid URLs"""
        with pytest.raises(ValueError):
            parse_github_url("https://gitlab.com/owner/repo")
        
        with pytest.raises(ValueError):
            parse_github_url("https://github.com/")
    
    def test_validate_github_url(self):
        """Test GitHub URL validation"""
        assert validate_github_url("https://github.com/owner/repo")
        assert validate_github_url("https://github.com/owner/repo.git")
        assert not validate_github_url("https://gitlab.com/owner/repo")
        assert not validate_github_url("invalid-url")
    
    @pytest.mark.asyncio
    async def test_github_analyzer_initialization(self, github_analyzer):
        """Test GitHub analyzer initialization"""
        assert github_analyzer.config['github.token'] == 'test_token'
        assert github_analyzer.github_token == 'test_token'
        assert github_analyzer.temp_dir is None
    
    @pytest.mark.asyncio
    @patch('git.Repo.clone_from')
    async def test_clone_repository(self, mock_clone, github_analyzer):
        """Test repository cloning"""
        mock_repo = Mock()
        mock_clone.return_value = mock_repo
        
        with patch('tempfile.mkdtemp', return_value='/tmp/test'):
            repo_path = await github_analyzer._clone_repository(
                "https://github.com/test/repo", 
                "main"
            )
            
            assert repo_path == '/tmp/test/repo'
            mock_clone.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_discover_files(self, github_analyzer, tmp_path):
        """Test file discovery in repository"""
        # Create test files
        (tmp_path / "app.js").write_text("console.log('hello');")
        (tmp_path / "contract.sol").write_text("pragma solidity ^0.8.0;")
        (tmp_path / "node_modules" / "test.js").mkdir(parents=True)
        (tmp_path / "node_modules" / "test.js").write_text("// dependency")
        
        files = await github_analyzer._discover_files(str(tmp_path))
        
        file_names = [Path(f).name for f in files]
        assert "app.js" in file_names
        assert "contract.sol" in file_names
        assert "test.js" not in file_names  # Should be excluded
    
    def test_filter_security_files(self, github_analyzer):
        """Test filtering security-relevant files"""
        all_files = [
            "/repo/app.js",
            "/repo/contract.sol", 
            "/repo/test.py",
            "/repo/image.png",
            "/repo/README.md",
            "/repo/package.json"
        ]
        
        security_files = github_analyzer._filter_security_files(all_files)
        
        assert "/repo/app.js" in security_files
        assert "/repo/contract.sol" in security_files
        assert "/repo/test.py" in security_files
        assert "/repo/package.json" in security_files
        assert "/repo/image.png" not in security_files
    
    def test_get_file_language(self, github_analyzer):
        """Test file language detection"""
        assert github_analyzer._get_file_language("/path/to/file.sol") == "solidity"
        assert github_analyzer._get_file_language("/path/to/file.js") == "javascript"
        assert github_analyzer._get_file_language("/path/to/file.py") == "python"
        assert github_analyzer._get_file_language("/path/to/unknown.xyz") == "unknown"
    
    def test_calculate_file_risk_score(self, github_analyzer):
        """Test file risk score calculation"""
        findings = [
            Mock(severity="critical", confidence_score=90),
            Mock(severity="high", confidence_score=80),
            Mock(severity="medium", confidence_score=70)
        ]
        
        score = github_analyzer._calculate_file_risk_score(findings)
        assert 0 <= score <= 100
        assert score > 50  # Should be high with critical/high findings
    
    def test_generate_file_recommendations(self, github_analyzer):
        """Test file-specific recommendation generation"""
        findings = [Mock(severity="critical", tool_evidence="bandit")]
        recommendations = github_analyzer._generate_file_recommendations(findings, "python")
        
        assert len(recommendations) > 0
        assert any("URGENT" in rec for rec in recommendations)


class TestUniversalLanguageDetection:
    """Test universal language detection and analysis"""
    
    @pytest.fixture
    def language_detector(self):
        """Create language detector instance"""
        return UniversalLanguageDetector()
    
    def test_language_registry_completeness(self, language_detector):
        """Test that language registry is comprehensive"""
        languages = language_detector.languages
        
        # Test Web2 languages
        assert 'javascript' in languages
        assert 'typescript' in languages
        assert 'python' in languages
        assert 'java' in languages
        assert 'go' in languages
        assert 'rust' in languages
        assert 'php' in languages
        
        # Test Web3 languages
        assert 'solidity' in languages
        assert 'vyper' in languages
        assert 'cairo' in languages
        assert 'move' in languages
        
        # Test mobile languages
        assert 'swift' in languages
        assert 'kotlin' in languages
        assert 'dart' in languages
        
        # Test systems languages
        assert 'c' in languages
        assert 'cpp' in languages
    
    def test_extension_mapping(self, language_detector):
        """Test file extension to language mapping"""
        ext_map = language_detector.extension_map
        
        assert ext_map['.js'] == 'javascript'
        assert ext_map['.py'] == 'python'
        assert ext_map['.sol'] == 'solidity'
        assert ext_map['.rs'] == 'rust'
        assert ext_map['.go'] == 'go'
        assert ext_map['.swift'] == 'swift'
    
    def test_language_detection_by_extension(self, language_detector):
        """Test language detection by file extension"""
        test_cases = [
            ('contract.sol', 'solidity', 0.9),
            ('app.js', 'javascript', 0.9),
            ('main.py', 'python', 0.9),
            ('service.go', 'go', 0.9),
            ('lib.rs', 'rust', 0.9),
            ('unknown.xyz', 'unknown', 0.0)
        ]
        
        for filename, expected_lang, min_confidence in test_cases:
            lang, confidence = language_detector.detect_language(filename)
            assert lang == expected_lang
            assert confidence >= min_confidence
    
    def test_language_detection_by_content(self, language_detector):
        """Test content-based language detection"""
        test_cases = [
            ('test.unknown', 'pragma solidity ^0.8.0;\ncontract Test {}', 'solidity'),
            ('test.unknown', 'def main():\n    print("hello")', 'python'),
            ('test.unknown', 'package main\nimport "fmt"', 'go'),
            ('test.unknown', 'fn main() {\n    println!("hello");\n}', 'rust')
        ]
        
        for filename, content, expected_lang in test_cases:
            lang, confidence = language_detector.detect_language(filename, content)
            assert lang == expected_lang
            assert confidence > 0
    
    def test_get_security_tools_for_language(self, language_detector):
        """Test security tool recommendations by language"""
        # Test Web2 languages
        py_tools = language_detector.get_security_tools_for_language('python')
        assert 'bandit' in py_tools
        assert 'semgrep' in py_tools
        
        js_tools = language_detector.get_security_tools_for_language('javascript')
        assert 'semgrep' in js_tools
        assert 'npm_audit' in js_tools
        
        # Test Web3 languages
        sol_tools = language_detector.get_security_tools_for_language('solidity')
        assert 'slither' in sol_tools
        assert 'mythril' in sol_tools
        
        # Test Go
        go_tools = language_detector.get_security_tools_for_language('go')
        assert 'gosec' in go_tools
    
    def test_language_categories(self, language_detector):
        """Test language categorization"""
        # Test Web3 categorization
        sol_info = language_detector.get_language_info('solidity')
        assert sol_info.category == LanguageCategory.WEB3_SMART_CONTRACT
        assert sol_info.analysis_priority == 10
        
        # Test mobile categorization
        swift_info = language_detector.get_language_info('swift')
        assert swift_info.category == LanguageCategory.MOBILE
        
        # Test systems categorization
        c_info = language_detector.get_language_info('c')
        assert c_info.category == LanguageCategory.SYSTEMS
        assert c_info.analysis_priority == 10
    
    def test_vulnerability_patterns(self, language_detector):
        """Test vulnerability pattern detection"""
        sol_info = language_detector.get_language_info('solidity')
        assert 'reentrancy' in sol_info.vulnerability_patterns
        assert 'integer_overflow' in sol_info.vulnerability_patterns
        
        py_info = language_detector.get_language_info('python')
        assert 'sql_injection' in py_info.vulnerability_patterns
        assert 'code_injection' in py_info.vulnerability_patterns
    
    @pytest.mark.asyncio
    async def test_analyze_project_languages(self, language_detector, tmp_path):
        """Test project-wide language analysis"""
        # Create test project structure
        (tmp_path / "app.js").write_text("console.log('hello');")
        (tmp_path / "contract.sol").write_text("pragma solidity ^0.8.0;")
        (tmp_path / "main.py").write_text("print('hello')")
        (tmp_path / "service.go").write_text("package main")
        
        analysis = language_detector.analyze_project_languages(str(tmp_path))
        
        assert analysis['total_files'] == 4
        assert analysis['languages_detected'] >= 4
        assert 'javascript' in analysis['language_breakdown']
        assert 'solidity' in analysis['language_breakdown']
        assert 'python' in analysis['language_breakdown']
        assert 'go' in analysis['language_breakdown']
        
        # Check Web3 detection
        assert 'solidity' in analysis['web3_languages']
        
        # Check security priorities
        assert len(analysis['security_priority_languages']) > 0


class TestIntegration:
    """Integration tests for GitHub + Language detection"""
    
    @pytest.mark.asyncio
    @patch('git.Repo.clone_from')
    async def test_end_to_end_github_analysis(self, mock_clone):
        """Test complete GitHub analysis workflow"""
        # Mock repository setup
        mock_repo = Mock()
        mock_clone.return_value = mock_repo
        
        config = {
            'github.token': 'test_token',
            'llm.provider': 'mock',
            'tools.enabled': ['semgrep']
        }
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            # Create mock repository content
            repo_path = Path(tmp_dir) / "repo"
            repo_path.mkdir()
            
            (repo_path / "contract.sol").write_text("""
pragma solidity ^0.8.0;

contract VulnerableContract {
    mapping(address => uint256) public balances;
    
    function withdraw() public {
        uint256 amount = balances[msg.sender];
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success);
        balances[msg.sender] = 0; // Reentrancy vulnerability
    }
}
""")
            
            (repo_path / "app.js").write_text("""
const express = require('express');
const app = express();

app.get('/user/:id', (req, res) => {
    const id = req.params.id;
    const query = "SELECT * FROM users WHERE id = " + id; // SQL injection
    // ... rest of code
});
""")
            
            # Mock the clone to return our test directory
            with patch.object(GitHubRepositoryAnalyzer, '_clone_repository', 
                            return_value=str(repo_path)):
                analyzer = GitHubRepositoryAnalyzer(config)
                
                # Mock the analysis engine to return test findings
                test_findings = [
                    Finding(
                        id="test-1",
                        title="Reentrancy vulnerability",
                        description="Potential reentrancy attack",
                        severity="Critical",
                        confidence_score=95,
                        file=str(repo_path / "contract.sol"),
                        line_number=8,
                        category="smart_contract",
                        tool_evidence={"tool": "slither"}
                    ),
                    Finding(
                        id="test-2", 
                        title="SQL injection",
                        description="Potential SQL injection",
                        severity="High",
                        confidence_score=85,
                        file=str(repo_path / "app.js"),
                        line_number=5,
                        category="web_security",
                        tool_evidence={"tool": "semgrep"}
                    )
                ]
                
                with patch.object(analyzer.analysis_engine, 'analyze_workspace',
                                return_value={'findings': test_findings, 'metadata': {}}):
                    results = await analyzer.analyze_repository(
                        "https://github.com/test/repo",
                        scan_mode="comprehensive"
                    )
                
                # Verify results
                assert 'repository' in results
                assert 'findings' in results
                assert 'file_analysis' in results
                
                # Check repository metadata
                repo_info = results['repository']
                assert repo_info['url'] == "https://github.com/test/repo"
                assert repo_info['branch'] == "main"
                assert len(repo_info['languages_detected']) >= 2
                assert 'solidity' in repo_info['languages_detected']
                assert 'javascript' in repo_info['languages_detected']
                
                # Check findings
                assert len(results['findings']) == 2
                severities = [f.severity for f in results['findings']]
                assert "Critical" in severities
                assert "High" in severities
                
                # Check file analysis
                file_analysis = results['file_analysis']
                assert len(file_analysis) >= 2
                
                for file_path, analysis in file_analysis.items():
                    assert 'language' in analysis
                    assert 'findings_count' in analysis
                    assert 'risk_score' in analysis
                    assert 'recommendations' in analysis


class TestPerformance:
    """Performance tests for large repositories"""
    
    @pytest.mark.asyncio
    async def test_large_repository_analysis(self):
        """Test analysis performance on large repository structure"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            # Create large project structure
            project_path = Path(tmp_dir)
            
            # Create multiple directories with various file types
            for i in range(10):
                dir_path = project_path / f"module_{i}"
                dir_path.mkdir()
                
                # Create various file types
                (dir_path / f"component_{i}.js").write_text("export default {};")
                (dir_path / f"contract_{i}.sol").write_text("pragma solidity ^0.8.0;")
                (dir_path / f"service_{i}.py").write_text("def service(): pass")
                (dir_path / f"handler_{i}.go").write_text("package main")
            
            # Test language analysis performance
            import time
            start_time = time.time()
            
            analysis = analyze_project_languages(str(project_path))
            
            end_time = time.time()
            analysis_time = end_time - start_time
            
            # Should complete within reasonable time
            assert analysis_time < 5.0  # 5 seconds max
            
            # Verify results
            assert analysis['total_files'] == 40
            assert analysis['languages_detected'] >= 4
            assert 'javascript' in analysis['language_breakdown']
            assert 'solidity' in analysis['language_breakdown']
            assert 'python' in analysis['language_breakdown']
            assert 'go' in analysis['language_breakdown']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])