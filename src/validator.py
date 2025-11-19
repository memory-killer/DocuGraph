import subprocess
import os
from typing import Tuple

class PlantUMLValidator:
    def __init__(self, jar_path: str = "plantuml.jar"):
        self.jar_path = os.path.abspath(jar_path)

    def validate(self, plantuml_code: str) -> Tuple[bool, str]:
        """
        Validates PlantUML code syntax using the jar.
        Returns (is_valid, error_message).
        """
        if not os.path.exists(self.jar_path):
            return False, f"PlantUML jar not found at {self.jar_path}"

        try:
            # Run plantuml -syntax
            process = subprocess.Popen(
                ['java', '-jar', self.jar_path, '-syntax', '-pipe'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=plantuml_code)

            # PlantUML -syntax returns 0 on success, non-zero on failure (usually)
            # However, sometimes it just prints to stderr.
            # Let's check exit code and output.
            
            # If the output contains "Syntax Error?", it's an error.
            # stdout usually contains the description of the error if any.
            
            if process.returncode == 0:
                # Even with 0, check for "Syntax Error" in stdout just in case
                if "Syntax Error" in stdout:
                    return False, stdout.strip()
                return True, "OK"
            else:
                return False, stderr.strip() or stdout.strip()

        except Exception as e:
            return False, str(e)

if __name__ == "__main__":
    validator = PlantUMLValidator()
    valid_code = "@startuml\nclass A\n@enduml"
    invalid_code = "@startuml\nclass A {\n@enduml"
    
    print(f"Valid: {validator.validate(valid_code)}")
    print(f"Invalid: {validator.validate(invalid_code)}")
