from typing import TypedDict, List, Dict
from typing_extensions import Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import os

from src.analyzer import CppAnalyzer
from src.validator import PlantUMLValidator

class AgentState(TypedDict):
    source_code: str
    skeleton_code: str
    plantuml_code: str
    validation_error: str
    retry_count: int
    messages: List[AnyMessage]
    diagram_type: str # "class" or "sequence"
    target_function: str # Optional, for sequence diagram

class UmlGenerationAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0)
        self.analyzer = CppAnalyzer()
        self.validator = PlantUMLValidator()
        # Ensure API key is set or handle it
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
             # Fallback or error. For now, assuming it's there or user will provide it.
             pass

    def analyze_code(self, state: AgentState):
        """Analyzes C++ code using Tree-sitter."""
        print("Analyzing code...")
        code = state["source_code"]
        diagram_type = state.get("diagram_type", "class")
        
        # Include bodies if generating sequence diagram
        include_bodies = (diagram_type == "sequence")
        
        if diagram_type == "sequence":
            target = state.get("target_function", "")
            if target:
                if not self.analyzer.validate_target(code, target):
                    raise ValueError(f"Target function '{target}' not found in source code.")
        
        skeleton = self.analyzer.analyze(code, include_bodies=include_bodies)
        
        return {"skeleton_code": skeleton}

    def generate_uml(self, state: AgentState):
        """Generates PlantUML from skeleton."""
        skeleton = state["skeleton_code"]
        diagram_type = state.get("diagram_type", "class")
        target = state.get("target_function", "")
        
        if diagram_type == "sequence":
            system_prompt = """You are an expert software architect.
            Your task is to generate a PlantUML SEQUENCE diagram from the provided C++ code skeleton.
            
            Rules:
            1. Focus on the flow of logic.
            2. Use `participant` to define actors/classes.
            3. Use `->` for synchronous calls and `-->` for return values (optional but good for clarity).
            4. If a target function is specified, trace its execution flow.
            5. If no target is specified, infer the main entry point or the most complex method.
            6. Output ONLY the PlantUML code, starting with @startuml and ending with @enduml.
            """
            if target:
                user_prompt = f"Trace the execution flow starting from function: '{target}'.\n\nCode:\n{skeleton}"
            else:
                user_prompt = f"Generate a sequence diagram for the main logic flow.\n\nCode:\n{skeleton}"
                
        else: # Default to class diagram
            system_prompt = """You are an expert software architect.
            Your task is to generate a PlantUML CLASS diagram from the provided C++ code skeleton.
            
            Rules:
            1. Use `class` keyword for classes.
            2. Use `<|--` for inheritance.
            3. Show public methods and fields.
            4. Use `ortho` linetype for better visualization.
            5. Do NOT include standard library classes (std::*) in the diagram unless critical.
            6. Output ONLY the PlantUML code, starting with @startuml and ending with @enduml.
            """
            user_prompt = f"Here is the C++ code skeleton:\n\n{skeleton}"
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = self.llm.invoke(messages)
        content = response.content.strip()
        
        if "```plantuml" in content:
            content = content.split("```plantuml")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
            
        return {"plantuml_code": content, "retry_count": 0}

    def validate_uml(self, state: AgentState):
        """Validates the generated PlantUML."""
        code = state["plantuml_code"]
        is_valid, error = self.validator.validate(code)
        
        if is_valid:
            return {"validation_error": None}
        else:
            return {"validation_error": error, "retry_count": state["retry_count"] + 1}

    def reflect_fix(self, state: AgentState):
        """Fixes the PlantUML based on validation error."""
        code = state["plantuml_code"]
        error = state["validation_error"]
        
        prompt = f"""The following PlantUML code has a syntax error:
        
        Code:
        {code}
        
        Error:
        {error}
        
        Please fix the code. Output ONLY the fixed PlantUML code."""
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        
        if "```plantuml" in content:
            content = content.split("```plantuml")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
            
        return {"plantuml_code": content}

    def should_continue(self, state: AgentState):
        if state["validation_error"] is None:
            return END
        if state["retry_count"] > 3:
            return END # Give up after 3 retries
        return "reflect"

    def build_graph(self):
        workflow = StateGraph(AgentState)
        
        workflow.add_node("analyze", self.analyze_code)
        workflow.add_node("generate", self.generate_uml)
        workflow.add_node("validate", self.validate_uml)
        workflow.add_node("reflect", self.reflect_fix)
        
        workflow.set_entry_point("analyze")
        workflow.add_edge("analyze", "generate")
        workflow.add_edge("generate", "validate")
        
        workflow.add_conditional_edges(
            "validate",
            self.should_continue,
            {
                END: END,
                "reflect": "reflect"
            }
        )
        
        workflow.add_edge("reflect", "validate")
        
        return workflow.compile()
