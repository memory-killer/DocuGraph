import tree_sitter_cpp
from tree_sitter import Language, Parser

class CppAnalyzer:
    def __init__(self):
        self.CPP_LANGUAGE = Language(tree_sitter_cpp.language())
        self.parser = Parser(self.CPP_LANGUAGE)

    def analyze(self, code: str, include_bodies: bool = False) -> str:
        """
        Parses C++ code and returns a skeleton representation suitable for LLM consumption.
        Extracts classes, inheritance, and public methods.
        If include_bodies is True, includes full function bodies.
        """
        tree = self.parser.parse(bytes(code, "utf8"))
        

        
        skeleton = []
        
        # We need to group captures by class instance. 
        # Since captures are flat, we iterate and reconstruct.
        # A better approach for tree-sitter is to traverse the tree or use specific node processing.
        
        # Let's traverse the tree to find classes
        self._traverse_node(tree.root_node, skeleton, include_bodies)
        
        return "\\n".join(skeleton)

    def _traverse_node(self, node, skeleton, include_bodies):
        if node.type == 'class_specifier':
            self._process_class(node, skeleton, include_bodies)
            return # Don't traverse inside class again with generic traversal

        for child in node.children:
            self._traverse_node(child, skeleton, include_bodies)

    def _process_class(self, node, skeleton, include_bodies):
        class_name = node.child_by_field_name('name').text.decode('utf8')
        bases = []
        
        # Check for base classes
        # Check for base classes
        base_clause = None
        for child in node.children:
            if child.type == 'base_class_clause':
                base_clause = child
                break
        
        if base_clause:
            # Iterate children to find type identifiers and access specifiers
            # Example: : public User
            current_access = ""
            for child in base_clause.children:
                if child.type == 'access_specifier':
                    current_access = child.text.decode('utf8')
                elif child.type == 'type_identifier' or child.type == 'qualified_identifier':
                    base_name = child.text.decode('utf8')
                    if current_access:
                        bases.append(f"{current_access} {base_name}")
                        current_access = "" # Reset
                    else:
                        bases.append(base_name)

        skeleton.append(f"class {class_name}")
        if bases:
            skeleton[-1] += f" : {', '.join(bases)}"
        skeleton[-1] += " {"

        # Process body for public methods
        body = node.child_by_field_name('body')
        if body:
            current_access = 'private' # Default for class
            for child in body.children:
                if child.type == 'access_specifier':
                    # "public:"
                    if 'public' in child.text.decode('utf8'):
                        current_access = 'public'
                    else:
                        current_access = 'private' # protected treated as private for now
                
                if current_access == 'public':
                    if child.type == 'function_definition' or child.type == 'field_declaration':
                        # Extract signature
                        # This is a bit hacky, ideally we reconstruct from nodes
                        # But taking the text of the declaration part is easier
                        
                        # For function definition: type declarator body
                        # We want type and declarator
                        
                        decl_text = ""
                        if child.type == 'function_definition':
                            if include_bodies:
                                # Include the whole function definition
                                decl_text = child.text.decode('utf8')
                            else:
                                # Exclude body
                                type_node = child.child_by_field_name('type')
                                decl_node = child.child_by_field_name('declarator')
                                if type_node and decl_node:
                                    decl_text = f"{type_node.text.decode('utf8')} {decl_node.text.decode('utf8')};"
                        elif child.type == 'field_declaration':
                            decl_text = child.text.decode('utf8')
                        
                        if decl_text:
                            # Indent for readability
                            lines = decl_text.split('\n')
                            for line in lines:
                                skeleton.append(f"  {line}")

        skeleton.append("};")
        skeleton.append("")

    def validate_target(self, code: str, target: str) -> bool:
        """
        Checks if the target function exists in the code.
        Target can be a simple name (e.g., 'main') or qualified (e.g., 'User::login').
        """
        tree = self.parser.parse(bytes(code, "utf8"))
        
        # Simple check: traverse and find function_definition or field_declaration with matching name
        found = False
        
        def check_node(node):
            nonlocal found
            if found: return
            
            if node.type == 'function_definition' or node.type == 'field_declaration':
                # Check function name
                declarator = node.child_by_field_name('declarator')
                if declarator:
                    # Handle qualified names in declarator if possible, or just simple name
                    # This is a simplified check.
                    if target in declarator.text.decode('utf8'):
                        found = True
                        return
            
            for child in node.children:
                check_node(child)
                
        check_node(tree.root_node)
        return found

if __name__ == "__main__":
    # Quick test
    code = """
    class A { public: void foo(); };
    class B : public A { void bar(); };
    """
    analyzer = CppAnalyzer()
    print(analyzer.analyze(code))
