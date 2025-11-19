import pytest
from src.analyzer import CppAnalyzer

def test_analyzer_include_bodies():
    code = """
    class User {
    public:
        void login() {
            log("login");
            db.query();
        }
    };
    """
    analyzer = CppAnalyzer()
    skeleton = analyzer.analyze(code, include_bodies=True)
    
    # Check that body content is present
    assert 'log("login");' in skeleton
    assert 'db.query();' in skeleton
    assert 'void login() {' in skeleton

def test_analyzer_exclude_bodies():
    code = """
    class User {
    public:
        void login() {
            log("login");
        }
    };
    """
    analyzer = CppAnalyzer()
    skeleton = analyzer.analyze(code, include_bodies=False)
    
    # Check that body content is NOT present
    assert 'log("login");' not in skeleton
    assert 'void login();' in skeleton or 'void login() ;' in skeleton
