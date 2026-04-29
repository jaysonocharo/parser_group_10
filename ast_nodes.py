# # Abstract Syntax Tree definitions

class ASTNode: 
    pass

class NumberNode(ASTNode):
    def __init__(self, value): self.value = value
    def __repr__(self): return f"Num({self.value})"

class StringNode(ASTNode):
    def __init__(self, value): self.value = value
    def __repr__(self): return f"Str({self.value})"

class IdentifierNode(ASTNode):
    def __init__(self, name): self.name = name
    def __repr__(self): return f"Id({self.name})"

class BinOpNode(ASTNode):
    def __init__(self, left, op, right):
        self.left = left; self.op = op; self.right = right
    def __repr__(self): return f"BinOp({self.left} {self.op} {self.right})"

class AssignmentNode(ASTNode):
    def __init__(self, identifier, expression):
        self.identifier = identifier; self.expression = expression
    def __repr__(self): return f"Assign({self.identifier}, {self.expression})"

class PrintNode(ASTNode):
    def __init__(self, expression): self.expression = expression
    def __repr__(self): return f"Print({self.expression})"

class IfNode(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition; self.body = body
    def __repr__(self): return f"If({self.condition}, Block({self.body}))"

class WhileNode(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition; self.body = body
    def __repr__(self): return f"While({self.condition}, Block({self.body}))"

class ReturnNode(ASTNode):
    def __init__(self, expression):
        self.expression = expression
    def __repr__(self):
        if self.expression:
            return f"Return({self.expression})"
        return "Return()"