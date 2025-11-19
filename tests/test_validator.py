import pytest
from src.validator import PlantUMLValidator
import os

def test_validator_valid():
    validator = PlantUMLValidator()
    if not os.path.exists(validator.jar_path):
        pytest.skip("plantuml.jar not found")
    
    code = "@startuml\nclass A\n@enduml"
    is_valid, msg = validator.validate(code)
    assert is_valid
    assert msg == "OK"

def test_validator_invalid():
    validator = PlantUMLValidator()
    if not os.path.exists(validator.jar_path):
        pytest.skip("plantuml.jar not found")
        
    code = "@startuml\nclass A {\n@enduml"
    is_valid, msg = validator.validate(code)
    assert not is_valid
    assert "Syntax Error" in msg or "Error" in msg
