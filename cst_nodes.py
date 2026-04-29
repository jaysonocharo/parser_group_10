# Concrete Syntax Tree definitions

class CSTNode:
    def __init__(self, name):
        self.name = name
        self.children = []

class CSTLeaf:
    def __init__(self, token_type, value):
        self.token_type = token_type
        self.value = value

def print_cst(node, prefix="", is_last=True):
    """Recursively prints the CST in a clean ASCII format."""
    branch = "└── " if is_last else "├── "
    
    if isinstance(node, CSTLeaf):
        val = repr(node.value) if node.token_type in ['NEWLINE', 'STRING'] else node.value
        print(f"{prefix}{branch}{node.token_type}: {val}")
    else:
        print(f"{prefix}{branch}{node.name}")
        new_prefix = prefix + ("    " if is_last else "│   ")
        for i, child in enumerate(node.children):
            print_cst(child, new_prefix, i == len(node.children) - 1)