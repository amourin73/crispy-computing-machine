from parser_ast import (
    Program, Function, Block, Assign, Print,
    If, While, Return, BinOp, Number, Var, Declare
)

class TAC:
    def __init__(self):
        self.code = []
        self.temp_counter = 0
        self.label_counter = 0

    def new_temp(self):
        self.temp_counter += 1
        return f"t{self.temp_counter}"

    def new_label(self):
        self.label_counter += 1
        return f"L{self.label_counter}"

    def emit(self, instr):
        self.code.append(instr)

    def generate(self, node, target=None):
        if isinstance(node, Program):
            for func in node.funcs:
                self.generate(func)
        elif isinstance(node, Function):
            self.emit(f"func {node.name}:")
            for stmt in node.body:
                self.generate(stmt)
        elif isinstance(node, Declare):
            pass
        elif isinstance(node, Assign):
            val = self.generate(node.expr)
            self.emit(f"{node.name} = {val}")
        elif isinstance(node, Print):
            val = self.generate(node.expr)
            self.emit(f"print {val}")
        elif isinstance(node, If):
            else_label = self.new_label()
            end_label = self.new_label()
            cond = self.generate(node.cond)
            self.emit(f"if {cond} == 0 goto {else_label}")
            self.generate(node.then_block)
            self.emit(f"goto {end_label}")
            self.emit(f"{else_label}:")
            if node.else_block:
                self.generate(node.else_block)
            self.emit(f"{end_label}:")
        elif isinstance(node, While):
            start_label = self.new_label()
            end_label = self.new_label()
            self.emit(f"{start_label}:")
            cond = self.generate(node.cond)
            self.emit(f"if {cond} == 0 goto {end_label}")
            self.generate(node.body)
            self.emit(f"goto {start_label}")
            self.emit(f"{end_label}:")
        elif isinstance(node, Return):
            val = self.generate(node.expr)
            self.emit(f"return {val}")
        elif isinstance(node, BinOp):
            left = self.generate(node.left)
            right = self.generate(node.right)
            temp = self.new_temp()
            self.emit(f"{temp} = {left} {node.op} {right}")
            return temp
        elif isinstance(node, Number):
            return str(node.value)
        elif isinstance(node, Var):
            return node.name
        elif isinstance(node, Block):
            for s in node.statements:
                self.generate(s)