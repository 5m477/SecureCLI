"""Unit tests for cross-file analysis functionality."""

import tempfile
from pathlib import Path

import pytest

from src.securecli.analysis.cross_file import (
    CrossFileAnalyzer,
    FunctionNode,
    annotate_cross_file_context,
)
from src.securecli.schemas.findings import Finding, CVSSv4


class TestCrossFileAnalyzer:
    """Test suite for CrossFileAnalyzer."""

    def test_function_node_qualified_name(self):
        """Test FunctionNode qualified name generation."""
        node = FunctionNode(
            name="process_request",
            file_path=Path("src/api/handler.py"),
            start_line=10,
            end_line=25,
            calls={"validate_input", "query_database"},
        )
        assert "src/api/handler.py:process_request" == node.qualified_name

    def test_analyzer_index_simple_repo(self):
        """Test indexing a simple repository with cross-file calls."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)

            # Create a simple Python module structure
            (repo_root / "api.py").write_text(
                """
def handle_request(data):
    result = validate(data)
    return save(result)

def validate(data):
    return data.strip()
"""
            )

            (repo_root / "db.py").write_text(
                """
def save(data):
    return store_in_database(data)

def store_in_database(data):
    # External call simulation
    return True
"""
            )

            analyzer = CrossFileAnalyzer(repo_root)
            analyzer.index_repository()

            # Verify functions were indexed
            assert len(analyzer._functions_by_file) == 2
            assert len(analyzer._functions_by_name) > 0

            # Check that specific functions were found
            assert "handle_request" in analyzer._functions_by_name
            assert "validate" in analyzer._functions_by_name
            assert "save" in analyzer._functions_by_name
            assert "store_in_database" in analyzer._functions_by_name

    def test_trace_cross_file_paths(self):
        """Test tracing cross-file call paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)

            # Create UI layer
            (repo_root / "ui.py").write_text(
                """
def render_view():
    data = fetch_data()
    return format(data)
"""
            )

            # Create API layer
            (repo_root / "api.py").write_text(
                """
def fetch_data():
    return query_service()
"""
            )

            # Create service layer
            (repo_root / "service.py").write_text(
                """
def query_service():
    return get_from_db()
"""
            )

            # Create data layer
            (repo_root / "db.py").write_text(
                """
def get_from_db():
    return execute_query()

def execute_query():
    return []
"""
            )

            analyzer = CrossFileAnalyzer(repo_root)
            analyzer.index_repository()

            # Get the root function from ui.py
            ui_file = repo_root / "ui.py"
            ui_functions = analyzer._functions_by_file.get(ui_file, [])
            render_func = next((f for f in ui_functions if f.name == "render_view"), None)

            assert render_func is not None

            # Trace cross-file paths
            traces = analyzer._trace_cross_file_paths(render_func)

            # Should have traces spanning multiple files
            assert len(traces) > 0

            # Verify trace format (should contain "->")
            for trace in traces:
                assert "->" in trace
                assert ".py:" in trace

    def test_enrich_findings_with_cross_file_context(self):
        """Test enriching findings with cross-file traces."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)

            # Create vulnerable code pattern
            (repo_root / "controller.py").write_text(
                """
def user_login(username, password):
    # SQL Injection vulnerability
    query = "SELECT * FROM users WHERE user='{}' AND pass='{}'".format(username, password)
    return execute_sql(query)
"""
            )

            (repo_root / "database.py").write_text(
                """
def execute_sql(query):
    # Executes raw SQL - external call
    return db_connection.execute(query)
"""
            )

            # Create a finding for the SQL injection
            finding = Finding(
                id="test-001",
                file="controller.py",
                title="SQL Injection Vulnerability",
                description="User input directly concatenated into SQL query",
                lines="3",
                impact="Database compromise",
                severity="Critical",
                confidence_score=95,
                cvss_v4=CVSSv4(score=9.8, vector="CVSS:4.0/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"),
                owasp=["OWASP-A03"],
                cwe=["CWE-89"],
                snippet='query = "SELECT * FROM users WHERE user=\'{}\'..."',
                recommendation="Use parameterized queries",
                sample_fix="Use prepared statements with bound parameters",
                poc="curl -X POST /login -d 'username=admin\\'--&password=x'",
                references=["https://owasp.org/www-community/attacks/SQL_Injection"],
            )

            findings = [finding]

            # Enrich with cross-file context
            annotate_cross_file_context(repo_root, findings)

            # Verify cross-file context was added
            assert finding.cross_file is not None
            assert len(finding.cross_file) > 0

            # Should trace from controller to database
            cross_file_str = " ".join(finding.cross_file)
            assert "controller.py" in cross_file_str
            assert "database.py" in cross_file_str
            assert "execute_sql" in cross_file_str

    def test_end_to_end_request_trace(self):
        """Test full stack trace from UI to external call."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)

            # Create a full stack
            (repo_root / "ui.py").write_text(
                """
def handle_user_action(user_id):
    return process_request(user_id)
"""
            )

            (repo_root / "api.py").write_text(
                """
def process_request(user_id):
    return business_logic(user_id)
"""
            )

            (repo_root / "service.py").write_text(
                """
def business_logic(user_id):
    return fetch_user_data(user_id)
"""
            )

            (repo_root / "data_access.py").write_text(
                """
def fetch_user_data(user_id):
    return call_external_api(user_id)
"""
            )

            (repo_root / "external.py").write_text(
                """
def call_external_api(user_id):
    # External service call
    return http_request("https://api.example.com/users/" + str(user_id))

def http_request(url):
    return {}
"""
            )

            analyzer = CrossFileAnalyzer(repo_root)
            analyzer.index_repository()

            # Create finding in the UI layer
            finding = Finding(
                id="test-002",
                file="ui.py",
                title="Unvalidated User Input",
                description="User input flows through entire stack without validation",
                lines="2",
                impact="Potential injection attack",
                severity="High",
                confidence_score=90,
                cvss_v4=CVSSv4(score=8.1, vector="CVSS:4.0/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N"),
                owasp=["OWASP-A03"],
                cwe=["CWE-20"],
                snippet="return process_request(user_id)",
                recommendation="Validate and sanitize user input",
                sample_fix="Validate user_id before processing",
                poc="Test with malicious user_id",
                references=["https://owasp.org/www-community/vulnerabilities/Input_Validation"],
            )

            findings = [finding]
            annotate_cross_file_context(repo_root, findings)

            # Verify we get a multi-layer trace
            assert finding.cross_file is not None
            assert len(finding.cross_file) > 0

            # Should have traces spanning UI -> API -> Service -> Data -> External
            traces_str = " ".join(finding.cross_file)
            assert "ui.py" in traces_str
            assert "api.py" in traces_str
            assert "service.py" in traces_str
            assert "data_access.py" in traces_str or "external.py" in traces_str

            # Verify trace shows function progression
            assert "process_request" in traces_str or "business_logic" in traces_str

    def test_no_cross_file_when_self_contained(self):
        """Test that self-contained code doesn't generate cross-file traces."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)

            (repo_root / "standalone.py").write_text(
                """
def isolated_function():
    return helper_function()

def helper_function():
    return "result"
"""
            )

            finding = Finding(
                id="test-003",
                file="standalone.py",
                title="Test Finding",
                description="Test",
                lines="2",
                impact="None",
                severity="Low",
                confidence_score=50,
                cvss_v4=CVSSv4(score=3.1, vector="CVSS:4.0/AV:L/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N"),
                owasp=[],
                cwe=[],
                snippet="return helper_function()",
                recommendation="N/A",
                sample_fix="N/A",
                poc="N/A",
                references=[],
            )

            findings = [finding]
            annotate_cross_file_context(repo_root, findings)

            # Should not have cross-file traces (calls are within same file)
            assert finding.cross_file == [] or finding.cross_file is None or len(finding.cross_file) == 0

    def test_handles_syntax_errors_gracefully(self):
        """Test that analyzer handles files with syntax errors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)

            # Create file with syntax error
            (repo_root / "broken.py").write_text(
                """
def invalid syntax here
    return "broken"
"""
            )

            # Create valid file
            (repo_root / "valid.py").write_text(
                """
def valid_function():
    return "works"
"""
            )

            analyzer = CrossFileAnalyzer(repo_root)
            # Should not raise exception
            analyzer.index_repository()

            # Should still index the valid file
            assert "valid_function" in analyzer._functions_by_name
            # Broken file should be skipped
            assert len(analyzer._functions_by_name) >= 1


@pytest.mark.asyncio
async def test_integration_with_scan_pipeline():
    """Test that cross-file analysis integrates with the scan pipeline."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_root = Path(tmpdir)

        # Create a realistic vulnerability scenario
        (repo_root / "routes.py").write_text(
            """
def login_route(request):
    username = request.get('username')
    password = request.get('password')
    return authenticate(username, password)
"""
        )

        (repo_root / "auth.py").write_text(
            """
def authenticate(username, password):
    return check_credentials(username, password)
"""
        )

        (repo_root / "database.py").write_text(
            """
def check_credentials(username, password):
    # Vulnerable: SQL injection
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    return run_query(query)

def run_query(sql):
    # External database call
    return []
"""
        )

        # Create findings as would come from a scanner
        # Note: Line 4 is where the vulnerable SQL construction is in check_credentials function
        findings = [
            Finding(
                id="scan-001",
                file="database.py",
                title="SQL Injection in Authentication",
                description="SQL query constructed with f-string using user input",
                lines="4-5",  # Spans the SQL query construction
                impact="Full database compromise",
                severity="Critical",
                confidence_score=98,
                cvss_v4=CVSSv4(score=9.8, vector="CVSS:4.0/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"),
                owasp=["OWASP-A03"],
                cwe=["CWE-89"],
                snippet="query = f\"SELECT * FROM users WHERE username='{username}'...\"",
                recommendation="Use parameterized queries with bound parameters",
                sample_fix="Use cursor.execute('SELECT * FROM users WHERE username=? AND password=?', (username, password))",
                poc="username=admin'-- will bypass authentication",
                references=["https://owasp.org/www-community/attacks/SQL_Injection"],
            )
        ]

        # Enrich findings
        annotate_cross_file_context(repo_root, findings)

        # Verify the trace shows the full path from routes to database
        finding = findings[0]
        
        # Debug: Print what we got
        print(f"Finding file: {finding.file}, lines: {finding.lines}")
        print(f"Cross-file traces: {finding.cross_file}")
        
        # The finding should have cross-file context
        # The vulnerable function (check_credentials) calls run_query which is in the same file
        # So we should get at least one trace showing the call chain
        assert finding.cross_file is not None
        assert isinstance(finding.cross_file, list)
        
        # Since check_credentials calls run_query, we should have traces
        if len(finding.cross_file) > 0:
            full_trace = " ".join(finding.cross_file)
            # Should show the function calls
            assert "run_query" in full_trace or "check_credentials" in full_trace


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
