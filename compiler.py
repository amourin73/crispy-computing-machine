import sys
from lexer import lexer
from parser_ast import Parser
from semantic import SymbolTable, analyze
from irgen import TAC
from codegen import MIPSGenerator
from ai_explainer import explain_error
from parser_ast import ASTNode

def compile_file(filename):
    with open(filename, 'r') as f:
        code = f.read()

    # Phase 1: Lexing
    lexer.input(code)
    tokens = list(lexer)
    print("===== Tokens =====")
    for tok in tokens:
        print(tok)

    # Phase 2: Parsing
    parser = Parser(code)
    ast, error = parser.parse()
    if error:
        print(f"Syntax error: {error}")
        explanation = explain_error(error, code)
        print("AI Explanation:", explanation)
        return

    print("\n===== AST (simplified) =====")
    print_ast(ast)

    # Phase 3: Semantic Analysis
    symtab = SymbolTable()
    try:
        analyze(ast, symtab)
        print("\nSemantic analysis passed.")
    except Exception as e:
        print(f"Semantic error: {e}")
        explanation = explain_error(str(e), code)
        print("AI Explanation:", explanation)
        return

    # Phase 4: IR Generation
    tac = TAC()
    tac.generate(ast)
    print("\n===== Three-Address Code =====")
    for instr in tac.code:
        print(instr)

    # Phase 5: Code Generation
    mips = MIPSGenerator(tac)
    mips.gen()
    print("\n===== MIPS Assembly =====")
    asm_text = "\n".join(mips.asm)
    print(asm_text)

    # Save to file
    with open("output.asm", "w") as out:
        out.write(asm_text)
    print("\nAssembly saved to output.asm")


def print_ast(node, indent=0):
    if node is None:
        return
    if isinstance(node, list):
        for n in node:
            print_ast(n, indent)
        return

    # Print current node
    print(" " * indent + type(node).__name__, end="")
    if hasattr(node, 'name'):
        print(f" ({node.name})", end="")
    elif hasattr(node, 'value'):
        print(f" ({node.value})", end="")
    print()

    # Recursively print children
    for attr, child in node.__dict__.items():
        if isinstance(child, ASTNode):
            print_ast(child, indent + 2)
        elif isinstance(child, list):
            for item in child:
                print_ast(item, indent + 2)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python compiler.py <source_file>")
    else:
        compile_file(sys.argv[1])