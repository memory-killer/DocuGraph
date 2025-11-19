import argparse
import sys
import os
from dotenv import load_dotenv
from src.workflow import UmlGenerationAgent

# Load environment variables from .env file
load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="Generate PlantUML from C++ code.")
    parser.add_argument("file", help="Path to the C++ source file")
    parser.add_argument("--output", "-o", help="Output file path (default: <input>.puml)")
    parser.add_argument("--type", "-t", choices=["class", "sequence"], default="class", help="Diagram type (class or sequence)")
    parser.add_argument("--target", help="Target function for sequence diagram (e.g. 'main' or 'User::login')")
    
    args = parser.parse_args()
    
    input_path = args.file
    if not os.path.exists(input_path):
        print(f"Error: File {input_path} not found.")
        sys.exit(1)
        
    if args.output:
        output_path = args.output
    else:
        output_path = os.path.splitext(input_path)[0] + ".puml"
        
    with open(input_path, "r") as f:
        source_code = f.read()
        
    print(f"Analyzing {input_path} for {args.type} diagram...")
    
    agent = UmlGenerationAgent()
    app = agent.build_graph()
    
    initial_state = {
        "source_code": source_code,
        "skeleton_code": "",
        "plantuml_code": "",
        "validation_error": None,
        "retry_count": 0,
        "messages": [],
        "diagram_type": args.type,
        "target_function": args.target
    }
    
    try:
        result = app.invoke(initial_state)
        
        plantuml_code = result["plantuml_code"]
        
        with open(output_path, "w") as f:
            f.write(plantuml_code)
            
        print(f"Successfully generated PlantUML to {output_path}")
        
    except Exception as e:
        print(f"Error during generation: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
