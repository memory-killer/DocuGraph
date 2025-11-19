import pytest
from src.analyzer import CppAnalyzer

def test_analyzer_simple_class():
    code = """
    class User {
    public:
        void login();
    };
    """
    analyzer = CppAnalyzer()
    skeleton = analyzer.analyze(code)
    assert "class User" in skeleton
    assert "void login();" in skeleton

def test_analyzer_inheritance():
    code = """
    class Admin : public User {
    };
    """
    analyzer = CppAnalyzer()
    skeleton = analyzer.analyze(code)
    assert "class Admin : public User" in skeleton
