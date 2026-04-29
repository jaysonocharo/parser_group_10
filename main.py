# main.py
import sys
from pprint import pprint

# Import modules
from parser import Parser
from cst_nodes import print_cst

try:
    from scanner import lex
except ImportError:
    print("Error: Could not import 'lex' from scanner.py. Ensure both files are in the same directory.")
    sys.exit(1)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python main.py <filename>")
        sys.exit(1)

    filename = sys.argv[1]
    
    try:
        with open(filename, 'r') as file:
            source_code = file.read()
            
        # 1. Scanner Phase
        print(f"--- Mini-Python Compiler Frontend ---")
        print(f"Reading file: {filename}\n")
        tokens = lex(source_code)
        
        print("--- Scanner Output (Token Stream) ---")
        for token in tokens:
            val = repr(token[1]) if token[0] in ['NEWLINE', 'STRING'] else token[1]
            print(f"Token(Type: {token[0]:<10}, Value: {val})")
        print("-" * 37 + "\n")
        
        # 2. Parser Phase
        parser = Parser(tokens)
        ast = parser.parse_program()
        
        print("✅ Parse successful!\n")
        
        # Output AST
        print("--- Abstract Syntax Tree (AST) ---")
        pprint(ast, indent=2, width=80)
        
        # Output CST
        print("\n--- Concrete Syntax Tree (CST) ---")
        for child in parser.cst_root.children:
            print_cst(child)
            
    except FileNotFoundError:
        print(f"Error: Could not find file '{filename}'.")
    except Exception as e:
        print(f"\n❌ {e}")