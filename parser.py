# parser.py
from errors import ParseError
from cst_nodes import CSTNode, CSTLeaf
from ast_nodes import (
    NumberNode, StringNode, IdentifierNode, BinOpNode,
    AssignmentNode, PrintNode, IfNode, WhileNode, ReturnNode
)

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current_token_idx = 0
        self.current_token = self.tokens[self.current_token_idx] if self.tokens else None
        
        # CST Tracking State
        self.cst_root = CSTNode("<program>")
        self.cst_stack = [self.cst_root]

    def enter_rule(self, rule_name):
        node = CSTNode(rule_name)
        self.cst_stack[-1].children.append(node)
        self.cst_stack.append(node)

    def exit_rule(self):
        self.cst_stack.pop()

    def advance(self):
        self.current_token_idx += 1
        if self.current_token_idx < len(self.tokens):
            self.current_token = self.tokens[self.current_token_idx]
        else:
            self.current_token = None

    def match(self, expected_type, expected_value=None):
        if self.current_token is None:
            self.error(f"Expected {expected_type} but reached end of file.")

        token_type, token_value = self.current_token
        
        if token_type == expected_type and (expected_value is None or token_value == expected_value):
            self.cst_stack[-1].children.append(CSTLeaf(token_type, token_value))
            self.advance()
            return token_value
        else:
            val_msg = f" '{expected_value}'" if expected_value else ""
            self.error(f"Expected {expected_type}{val_msg}, got {token_type} '{token_value}'")

    def error(self, message):
        raise ParseError(f"Syntax Error: {message}")

    # --- Phase 1: Program & Statements ---
    def parse_program(self):
        self.enter_rule("<program>")
        ast = self.parse_statement_list()
        
        if self.current_token is not None:
             self.error(f"Unexpected token at end of file: {self.current_token}")
             
        self.exit_rule()
        return ast

    def parse_statement_list(self):
        self.enter_rule("<statement_list>")
        statements = []
        statements.append(self.parse_statement())
        
        while self.current_token and (
            self.current_token[0] == 'ID' or 
            (self.current_token[0] == 'KEYWORD' and self.current_token[1] in ['print', 'if', 'while', 'return'])
        ):
            statements.append(self.parse_statement())
            
        self.exit_rule()
        return statements

    def parse_statement(self):
        self.enter_rule("<statement>")
        if self.current_token is None:
            self.error("Expected statement, got EOF")

        token_type, token_value = self.current_token

        if token_type == 'ID':
            node = self.parse_assignment()
        elif token_type == 'KEYWORD':
            if token_value == 'print':
                node = self.parse_print()
            elif token_value == 'if':
                node = self.parse_if()
            elif token_value == 'while':
                node = self.parse_while()
            elif token_value == 'return':
                node = self.parse_return()
        else:        
            self.error(f"Expected start of a statement, got {token_type} '{token_value}'")
            
        self.exit_rule()
        return node

    # --- Phase 3: Specific Statements ---
    def parse_assignment(self):
        self.enter_rule("<assignment>")
        id_val = self.match('ID')
        self.match('OP_PUNCT', '=')
        expr_node = self.parse_expression()
        self.match('NEWLINE')
        self.exit_rule()
        return AssignmentNode(IdentifierNode(id_val), expr_node)

    def parse_print(self):
        self.enter_rule("<print_stmt>")
        self.match('KEYWORD', 'print')
        self.match('OP_PUNCT', '(')
        expr_node = self.parse_expression()
        self.match('OP_PUNCT', ')')
        self.match('NEWLINE')
        self.exit_rule()
        return PrintNode(expr_node)

    def parse_if(self):
        self.enter_rule("<if_stmt>")
        self.match('KEYWORD', 'if')
        cond_node = self.parse_condition()
        self.match('OP_PUNCT', ':')
        self.match('NEWLINE')
        self.match('INDENT')
        body_nodes = self.parse_statement_list()
        self.match('DEDENT')
        self.exit_rule()
        return IfNode(cond_node, body_nodes)

    def parse_while(self):
        self.enter_rule("<while_stmt>")
        self.match('KEYWORD', 'while')
        cond_node = self.parse_condition()
        self.match('OP_PUNCT', ':')
        self.match('NEWLINE')
        self.match('INDENT')
        body_nodes = self.parse_statement_list()
        self.match('DEDENT')
        self.exit_rule()
        return WhileNode(cond_node, body_nodes)

    # --- Phase 2: Expressions & Precedence ---
    def parse_condition(self):
        self.enter_rule("<condition>")
        left_node = self.parse_expression()
        
        valid_rel_ops = ['<', '>', '==', '<=', '>=']
        if self.current_token and self.current_token[0] == 'OP_PUNCT' and self.current_token[1] in valid_rel_ops:
            op = self.current_token[1]
            self.match('OP_PUNCT', op)
            right_node = self.parse_expression()
            self.exit_rule()
            return BinOpNode(left_node, op, right_node)
        else:
            self.error(f"Expected relational operator ({', '.join(valid_rel_ops)}) in condition")

    def parse_expression(self):
        self.enter_rule("<expression>")
        left_node = self.parse_term()
        
        while self.current_token and self.current_token[0] == 'OP_PUNCT' and self.current_token[1] in ['+', '-']:
            op = self.current_token[1]
            self.match('OP_PUNCT', op)
            right_node = self.parse_term()
            left_node = BinOpNode(left_node, op, right_node)
            
        self.exit_rule()
        return left_node

    def parse_term(self):
        self.enter_rule("<term>")
        left_node = self.parse_factor()
        
        while self.current_token and self.current_token[0] == 'OP_PUNCT' and self.current_token[1] in ['*', '/']:
            op = self.current_token[1]
            self.match('OP_PUNCT', op)
            right_node = self.parse_factor()
            left_node = BinOpNode(left_node, op, right_node)
            
        self.exit_rule()
        return left_node

    def parse_factor(self):
        self.enter_rule("<factor>")
        if self.current_token is None:
            self.error("Expected factor, got EOF")

        token_type, token_value = self.current_token

        if token_type == 'NUMBER':
            val = self.match('NUMBER')
            node = NumberNode(val)
            
        elif token_type == 'STRING':
            val = self.match('STRING')
            node = StringNode(val)
            
        elif token_type == 'ID':
            val = self.match('ID')
            node = IdentifierNode(val)
            
        elif token_type == 'OP_PUNCT' and token_value == '(':
            self.match('OP_PUNCT', '(')           
            node = self.parse_expression()        
            self.match('OP_PUNCT', ')')           
            
        else:
            self.error(f"Expected ID, NUMBER, STRING, or '(', got {token_type} '{token_value}'")
            
        self.exit_rule()
        return node
    
    def parse_return(self):
        self.enter_rule("<return_stmt>")
        self.match('KEYWORD', 'return')
        
        if self.current_token and self.current_token[0] != 'NEWLINE':
            expr_node = self.parse_expression()
        else:
            expr_node = None
            
        self.match('NEWLINE')
        self.exit_rule()
        return ReturnNode(expr_node)