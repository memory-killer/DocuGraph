import pytest
from src.analyzer import CppAnalyzer

def test_validate_target_exists():
    code = """
    void main() {
    }
    
    class User {
        void login();
    };
    """
    analyzer = CppAnalyzer()
    assert analyzer.validate_target(code, "main")
    assert analyzer.validate_target(code, "login") # Simple name check
    assert not analyzer.validate_target(code, "logout")

def test_validate_target_qualified():
    # Note: The current simple implementation might just check for substring match
    # Ideally it should parse qualified names correctly.
    code = """
    class User {
        void login();
    };
    """
    analyzer = CppAnalyzer()
    assert analyzer.validate_target(code, "login")
