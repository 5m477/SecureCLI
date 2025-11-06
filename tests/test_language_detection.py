"""
Language Detection Test Suite
Comprehensive tests for universal language support
"""

import pytest
import tempfile
from pathlib import Path
from typing import Dict, Any

from securecli.languages.detector import (
    UniversalLanguageDetector,
    LanguageInfo,
    LanguageCategory,
    detect_file_language,
    get_security_tools_for_file,
    analyze_project_languages
)


class TestLanguageRegistry:
    """Test the comprehensive language registry"""
    
    def test_web2_frontend_languages(self):
        """Test Web2 frontend language support"""
        detector = UniversalLanguageDetector()
        
        frontend_langs = [
            'javascript', 'typescript', 'vue', 'svelte', 'html', 'css'
        ]
        
        for lang in frontend_langs:
            assert lang in detector.languages
            lang_info = detector.languages[lang]
            assert lang_info.category == LanguageCategory.WEB2_FRONTEND
    
    def test_web2_backend_languages(self):
        """Test Web2 backend language support"""
        detector = UniversalLanguageDetector()
        
        backend_langs = [
            'python', 'java', 'csharp', 'go', 'rust', 'php', 'ruby'
        ]
        
        for lang in backend_langs:
            assert lang in detector.languages
            lang_info = detector.languages[lang]
            assert lang_info.category in [LanguageCategory.WEB2_BACKEND, LanguageCategory.SYSTEMS]
    
    def test_web3_smart_contract_languages(self):
        """Test Web3 smart contract language support"""
        detector = UniversalLanguageDetector()
        
        web3_langs = ['solidity', 'vyper']
        
        for lang in web3_langs:
            assert lang in detector.languages
            lang_info = detector.languages[lang]
            assert lang_info.category == LanguageCategory.WEB3_SMART_CONTRACT
            assert lang_info.analysis_priority == 10
    
    def test_blockchain_l1_l2_languages(self):
        """Test Layer 1/Layer 2 blockchain language support"""
        detector = UniversalLanguageDetector()
        
        l1_l2_langs = ['cairo', 'move', 'func', 'tact', 'clarity', 'ink', 'cadence']
        
        for lang in l1_l2_langs:
            assert lang in detector.languages
            lang_info = detector.languages[lang]
            assert lang_info.category == LanguageCategory.BLOCKCHAIN_L1_L2
            assert lang_info.analysis_priority >= 8
    
    def test_mobile_languages(self):
        """Test mobile development language support"""
        detector = UniversalLanguageDetector()
        
        mobile_langs = ['swift', 'kotlin', 'dart']
        
        for lang in mobile_langs:
            assert lang in detector.languages
            lang_info = detector.languages[lang]
            assert lang_info.category == LanguageCategory.MOBILE
    
    def test_systems_languages(self):
        """Test systems programming language support"""
        detector = UniversalLanguageDetector()
        
        systems_langs = ['c', 'cpp', 'rust']
        
        for lang in systems_langs:
            assert lang in detector.languages
            lang_info = detector.languages[lang]
            assert lang_info.category in [LanguageCategory.SYSTEMS, LanguageCategory.WEB2_BACKEND]
            assert lang_info.analysis_priority >= 6
    
    def test_infrastructure_languages(self):
        """Test infrastructure and configuration language support"""
        detector = UniversalLanguageDetector()
        
        infra_langs = ['yaml', 'terraform', 'dockerfile']
        
        for lang in infra_langs:
            assert lang in detector.languages
            lang_info = detector.languages[lang]
            assert lang_info.category == LanguageCategory.INFRASTRUCTURE


class TestFileDetection:
    """Test file-based language detection"""
    
    @pytest.fixture
    def test_files(self):
        """Create test files with various extensions"""
        return {
            # Web2 Frontend
            'app.js': 'javascript',
            'component.jsx': 'javascript',
            'main.ts': 'typescript',
            'App.tsx': 'typescript',
            'Component.vue': 'vue',
            'Page.svelte': 'svelte',
            'index.html': 'html',
            'styles.css': 'css',
            'styles.scss': 'css',
            
            # Web2 Backend  
            'server.py': 'python',
            'main.java': 'java',
            'service.cs': 'csharp',
            'handler.go': 'go',
            'lib.rs': 'rust',
            'api.php': 'php',
            'controller.rb': 'ruby',
            
            # Web3 & Blockchain
            'token.sol': 'solidity',
            'vault.vy': 'vyper',
            'contract.cairo': 'cairo',
            'module.move': 'move',
            'wallet.fc': 'func',
            'nft.tact': 'tact',
            'defi.clar': 'clarity',
            'bridge.ink': 'ink',
            'flow.cdc': 'cadence',
            
            # Mobile
            'ViewController.swift': 'swift',
            'Activity.kt': 'kotlin',
            'widget.dart': 'dart',
            
            # Systems
            'kernel.c': 'c',
            'engine.cpp': 'cpp',
            
            # Infrastructure
            'deploy.yml': 'yaml',
            'main.tf': 'terraform',
            'Dockerfile': 'dockerfile',
            
            # Configuration
            'package.json': 'javascript',
            'tsconfig.json': 'typescript',
            'Cargo.toml': 'rust',
            'go.mod': 'go',
            'requirements.txt': 'python',
        }
    
    def test_extension_based_detection(self, test_files):
        """Test language detection based on file extensions"""
        for filename, expected_lang in test_files.items():
            detected_lang, confidence = detect_file_language(filename)
            assert detected_lang == expected_lang
            assert confidence >= 0.85  # High confidence for extension-based detection
    
    def test_content_based_detection(self):
        """Test language detection based on file content"""
        test_cases = [
            # Solidity
            ('contract.unknown', 'pragma solidity ^0.8.0;\ncontract Token {}', 'solidity'),
            ('vyper.unknown', '@external\ndef transfer(): pass', 'vyper'),
            
            # JavaScript/TypeScript
            ('script.unknown', 'const express = require("express");', 'javascript'),
            ('typed.unknown', 'interface User { name: string; }', 'typescript'),
            
            # Python
            ('app.unknown', 'def main():\n    print("hello")\n\nif __name__ == "__main__":', 'python'),
            
            # Go
            ('service.unknown', 'package main\nimport "fmt"\nfunc main() {}', 'go'),
            
            # Rust
            ('lib.unknown', 'fn main() {\n    println!("Hello");\n}', 'rust'),
        ]
        
        for filename, content, expected_lang in test_cases:
            detected_lang, confidence = detect_file_language(filename, content)
            assert detected_lang == expected_lang
            assert confidence > 0
    
    def test_filename_based_detection(self):
        """Test detection based on specific filenames"""
        filename_cases = [
            ('Dockerfile', 'dockerfile'),
            ('docker-compose.yml', 'yaml'),
            ('package.json', 'javascript'),
            ('tsconfig.json', 'typescript'),
            ('Cargo.toml', 'rust'),
            ('go.mod', 'go'),
            ('requirements.txt', 'python'),
        ]
        
        for filename, expected_lang in filename_cases:
            detected_lang, confidence = detect_file_language(filename)
            assert detected_lang == expected_lang
            assert confidence >= 0.85


class TestSecurityToolMapping:
    """Test security tool recommendations for languages"""
    
    def test_web2_security_tools(self):
        """Test security tools for Web2 languages"""
        # Python
        py_tools = get_security_tools_for_file('app.py')
        assert 'bandit' in py_tools
        assert 'semgrep' in py_tools
        assert 'safety' in py_tools
        
        # JavaScript
        js_tools = get_security_tools_for_file('app.js')
        assert 'semgrep' in js_tools
        assert 'eslint' in js_tools
        assert 'npm_audit' in js_tools
        
        # Go
        go_tools = get_security_tools_for_file('main.go')
        assert 'gosec' in go_tools
        assert 'semgrep' in go_tools
    
    def test_web3_security_tools(self):
        """Test security tools for Web3 languages"""
        # Solidity
        sol_tools = get_security_tools_for_file('contract.sol')
        assert 'slither' in sol_tools
        assert 'mythril' in sol_tools
        assert 'semgrep' in sol_tools
        
        # Vyper
        vy_tools = get_security_tools_for_file('contract.vy')
        assert 'slither' in vy_tools
        assert 'semgrep' in vy_tools
    
    def test_infrastructure_security_tools(self):
        """Test security tools for infrastructure languages"""
        # Terraform
        tf_tools = get_security_tools_for_file('main.tf')
        assert 'tfsec' in tf_tools
        assert 'checkov' in tf_tools
        
        # Dockerfile
        docker_tools = get_security_tools_for_file('Dockerfile')
        assert 'hadolint' in docker_tools
        assert 'docker_bench' in docker_tools


class TestVulnerabilityPatterns:
    """Test vulnerability pattern detection"""
    
    def test_web3_vulnerability_patterns(self):
        """Test Web3-specific vulnerability patterns"""
        detector = UniversalLanguageDetector()
        
        sol_info = detector.get_language_info('solidity')
        assert 'reentrancy' in sol_info.vulnerability_patterns
        assert 'integer_overflow' in sol_info.vulnerability_patterns
        assert 'access_control' in sol_info.vulnerability_patterns
        assert 'front_running' in sol_info.vulnerability_patterns
        
        vy_info = detector.get_language_info('vyper')
        assert 'reentrancy' in vy_info.vulnerability_patterns
        assert 'overflow' in vy_info.vulnerability_patterns
    
    def test_web2_vulnerability_patterns(self):
        """Test Web2-specific vulnerability patterns"""
        detector = UniversalLanguageDetector()
        
        py_info = detector.get_language_info('python')
        assert 'sql_injection' in py_info.vulnerability_patterns
        assert 'code_injection' in py_info.vulnerability_patterns
        assert 'deserialization' in py_info.vulnerability_patterns
        
        js_info = detector.get_language_info('javascript')
        assert 'XSS' in js_info.vulnerability_patterns
        assert 'prototype_pollution' in js_info.vulnerability_patterns
    
    def test_systems_vulnerability_patterns(self):
        """Test systems programming vulnerability patterns"""
        detector = UniversalLanguageDetector()
        
        c_info = detector.get_language_info('c')
        assert 'buffer_overflow' in c_info.vulnerability_patterns
        assert 'use_after_free' in c_info.vulnerability_patterns
        assert 'null_dereference' in c_info.vulnerability_patterns
        
        cpp_info = detector.get_language_info('cpp')
        assert 'buffer_overflow' in cpp_info.vulnerability_patterns
        assert 'use_after_free' in cpp_info.vulnerability_patterns


class TestProjectAnalysis:
    """Test project-wide language analysis"""
    
    @pytest.fixture
    def multi_language_project(self):
        """Create a multi-language test project"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            project_path = Path(tmp_dir)
            
            # Frontend
            (project_path / "src" / "frontend").mkdir(parents=True)
            (project_path / "src" / "frontend" / "app.js").write_text("console.log('frontend');")
            (project_path / "src" / "frontend" / "App.tsx").write_text("export default function App() {}")
            (project_path / "src" / "frontend" / "styles.css").write_text("body { margin: 0; }")
            
            # Backend
            (project_path / "src" / "backend").mkdir(parents=True)
            (project_path / "src" / "backend" / "server.py").write_text("def main(): pass")
            (project_path / "src" / "backend" / "api.go").write_text("package main")
            
            # Smart Contracts
            (project_path / "contracts").mkdir(parents=True)
            (project_path / "contracts" / "Token.sol").write_text("pragma solidity ^0.8.0;")
            (project_path / "contracts" / "Vault.vy").write_text("@external\ndef deposit(): pass")
            
            # Infrastructure
            (project_path / "Dockerfile").write_text("FROM node:16")
            (project_path / "docker-compose.yml").write_text("version: '3.8'")
            (project_path / "terraform" / "main.tf").mkdir(parents=True)
            (project_path / "terraform" / "main.tf").write_text("resource aws_instance test {}")
            
            # Config files
            (project_path / "package.json").write_text('{"name": "test"}')
            (project_path / "requirements.txt").write_text("flask==2.0.0")
            
            yield str(project_path)
    
    def test_comprehensive_project_analysis(self, multi_language_project):
        """Test comprehensive project language analysis"""
        analysis = analyze_project_languages(multi_language_project)
        
        # Basic metrics
        assert analysis['total_files'] >= 10
        assert analysis['languages_detected'] >= 8
        
        # Check language breakdown
        breakdown = analysis['language_breakdown']
        assert 'javascript' in breakdown
        assert 'typescript' in breakdown
        assert 'python' in breakdown
        assert 'go' in breakdown
        assert 'solidity' in breakdown
        assert 'vyper' in breakdown
        assert 'css' in breakdown
        assert 'yaml' in breakdown
        
        # Check Web3 languages are detected
        assert 'solidity' in analysis['web3_languages']
        assert 'vyper' in analysis['web3_languages']
        
        # Check security priority languages
        priority_langs = analysis['security_priority_languages']
        assert 'solidity' in priority_langs  # Priority 10
        assert 'python' in priority_langs   # Priority 9
        
        # Check recommended tools
        tools = analysis['recommended_tools']
        assert 'semgrep' in tools  # Universal tool
        assert 'slither' in tools  # For Solidity
        assert 'bandit' in tools   # For Python
    
    def test_web3_focused_project(self):
        """Test analysis of Web3-focused project"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            project_path = Path(tmp_dir)
            
            # Smart contracts
            (project_path / "contracts").mkdir(parents=True)
            (project_path / "contracts" / "Token.sol").write_text("pragma solidity ^0.8.0;")
            (project_path / "contracts" / "NFT.sol").write_text("pragma solidity ^0.8.0;")
            (project_path / "contracts" / "Vault.vy").write_text("@external\ndef deposit(): pass")
            
            # L1/L2 contracts
            (project_path / "l2").mkdir(parents=True)
            (project_path / "l2" / "bridge.cairo").write_text("func bridge_tokens(): end")
            (project_path / "l2" / "swap.move").write_text("module Swap {}")
            
            # Tests
            (project_path / "test" / "token.js").mkdir(parents=True)
            (project_path / "test" / "token.js").write_text("describe('Token', () => {});")
            
            analysis = analyze_project_languages(str(project_path))
            
            # Should detect Web3 focus
            assert len(analysis['web3_languages']) >= 4
            assert 'solidity' in analysis['web3_languages']
            assert 'vyper' in analysis['web3_languages']
            assert 'cairo' in analysis['web3_languages']
            assert 'move' in analysis['web3_languages']
            
            # Should recommend Web3 security tools
            tools = analysis['recommended_tools']
            assert 'slither' in tools
            assert 'mythril' in tools
    
    def test_performance_large_project(self):
        """Test performance on larger projects"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            project_path = Path(tmp_dir)
            
            # Create many files across different languages
            for i in range(50):
                (project_path / f"file_{i}.js").write_text(f"console.log({i});")
                (project_path / f"contract_{i}.sol").write_text(f"contract C{i} {{}}")
                (project_path / f"service_{i}.py").write_text(f"def func_{i}(): pass")
            
            import time
            start_time = time.time()
            
            analysis = analyze_project_languages(str(project_path))
            
            end_time = time.time()
            duration = end_time - start_time
            
            # Should complete reasonably fast
            assert duration < 3.0  # 3 seconds max for 150 files
            
            # Verify results
            assert analysis['total_files'] == 150
            assert analysis['languages_detected'] >= 3
            assert 'javascript' in analysis['language_breakdown']
            assert 'solidity' in analysis['language_breakdown']
            assert 'python' in analysis['language_breakdown']


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_empty_project(self):
        """Test analysis of empty project"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            analysis = analyze_project_languages(tmp_dir)
            
            assert analysis['total_files'] == 0
            assert analysis['languages_detected'] == 0
            assert analysis['primary_language'] == 'unknown'
            assert len(analysis['language_breakdown']) == 0
    
    def test_binary_files(self):
        """Test handling of binary files"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            project_path = Path(tmp_dir)
            
            # Create binary file
            (project_path / "binary.exe").write_bytes(b'\x00\x01\x02\x03')
            
            # Create text file
            (project_path / "script.py").write_text("print('hello')")
            
            analysis = analyze_project_languages(str(project_path))
            
            # Should only detect the text file
            assert analysis['total_files'] == 2
            assert 'python' in analysis['language_breakdown']
    
    def test_unknown_extensions(self):
        """Test handling of unknown file extensions"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            project_path = Path(tmp_dir)
            
            (project_path / "unknown.xyz").write_text("some content")
            (project_path / "script.py").write_text("print('hello')")
            
            analysis = analyze_project_languages(str(project_path))
            
            breakdown = analysis['language_breakdown']
            assert 'python' in breakdown
            # Unknown file should be categorized as 'unknown'
            assert 'unknown' in breakdown or breakdown['python']['files'] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])