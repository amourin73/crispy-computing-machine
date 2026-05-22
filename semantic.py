from parser_ast import (
    Program, Function, Block, Assign, Print,
    If, While, Return, BinOp, Number, Var, Declare   # add Declare
)

class SymbolTable:
    def __init__(self):
        self.scopes = [{}]

    def enter_scope(self):
        self.scopes.append({})

    def exit_scope(self):
        self.scopes.pop()

    def declare(self, name, type='int'):
        if name in self.scopes[-1]:
            raise Exception(f"Variable '{name}' already declared in this scope")
        self.scopes[-1][name] = type

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise Exception(f"Undefined variable '{name}'")

def analyze(node, symtab):
    if isinstance(node, Program):
        for func in node.funcs:
            analyze(func, symtab)
    elif isinstance(node, Function):
        symtab.enter_scope()
        for param in node.params:
            symtab.declare(param)
        for stmt in node.body:
            analyze(stmt, symtab)
        symtab.exit_scope()
    elif isinstance(node, Assign):
        symtab.lookup(node.name)          # check declared
        analyze(node.expr, symtab)
    elif isinstance(node, Print):
        analyze(node.expr, symtab)
    elif isinstance(node, If):
        analyze(node.cond, symtab)
        analyze(node.then_block, symtab)
        if node.else_block:
            analyze(node.else_block, symtab)
    elif isinstance(node, While):
        analyze(node.cond, symtab)
        analyze(node.body, symtab)
    elif isinstance(node, Return):
        analyze(node.expr, symtab)
    elif isinstance(node, BinOp):
        analyze(node.left, symtab)
        analyze(node.right, symtab)
    elif isinstance(node, Var):
        symtab.lookup(node.name)
    elif isinstance(node, Declare):
        symtab.declare(node.name)
    elif isinstance(node, Declare):
        # declaration needs no IR, skip
        pass
    # Number – nothing to check