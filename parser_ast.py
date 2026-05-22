from lexer import lexer



class ASTNode:
    pass

class Program(ASTNode):
    def __init__(self, funcs):
        self.funcs = funcs

class Function(ASTNode):
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body

class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class Assign(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

class Print(ASTNode):
    def __init__(self, expr):
        self.expr = expr

class If(ASTNode):
    def __init__(self, cond, then_block, else_block=None):
        self.cond = cond
        self.then_block = then_block
        self.else_block = else_block

class While(ASTNode):
    def __init__(self, cond, body):
        self.cond = cond
        self.body = body

class Return(ASTNode):
    def __init__(self, expr):
        self.expr = expr

class BinOp(ASTNode):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

class Number(ASTNode):
    def __init__(self, value):
        self.value = value

class Var(ASTNode):
    def __init__(self, name):
        self.name = name

class Declare(ASTNode):
    def __init__(self, name, var_type='int'):
        self.name = name
        self.var_type = var_type

# Parser class (recursive descent)
class Parser:
    def __init__(self, code):
        lexer.input(code)
        self.tokens = list(lexer)
        self.pos = 0
        self.error = None

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_type=None):
        tok = self.peek()
        if tok is None:
            raise Exception("Unexpected end of file")
        if expected_type and tok.type != expected_type:
            self.error = f"Expected {expected_type} but got {tok.type} ('{tok.value}') at line {tok.lineno}"
            raise Exception(self.error)
        self.pos += 1
        return tok

    def parse(self):
        try:
            funcs = []
            while self.peek():
                funcs.append(self.func())
            return Program(funcs), None
        except Exception as e:
            return None, str(e)

    def func(self):
        ret_type = self.consume('INT')  # only int return for simplicity
        name = self.consume('ID').value
        self.consume('LPAREN')
        self.consume('RPAREN')
        self.consume('LBRACE')
        stmts = []
        while self.peek() and self.peek().type != 'RBRACE':
            stmts.append(self.statement())
        self.consume('RBRACE')
        return Function(name, [], stmts)

    def statement(self):
        tok = self.peek()
        if tok.type == 'INT':
            self.consume('INT')
            name = self.consume('ID').value
            self.consume('SEMI')
            return Declare(name) # skip in AST, we'll handle symbol table later
        elif tok.type == 'ID':
            name = self.consume('ID').value
            self.consume('ASSIGN')
            expr = self.expr()
            self.consume('SEMI')
            return Assign(name, expr)
        elif tok.type == 'PRINT':
            self.consume('PRINT')
            self.consume('LPAREN')
            expr = self.expr()
            self.consume('RPAREN')
            self.consume('SEMI')
            return Print(expr)
        elif tok.type == 'IF':
            self.consume('IF')
            self.consume('LPAREN')
            cond = self.expr()
            self.consume('RPAREN')
            self.consume('LBRACE')
            then_block = self.block()
            self.consume('RBRACE')
            else_block = None
            if self.peek() and self.peek().type == 'ELSE':
                self.consume('ELSE')
                self.consume('LBRACE')
                else_block = self.block()
                self.consume('RBRACE')
            return If(cond, then_block, else_block)
        elif tok.type == 'WHILE':
            self.consume('WHILE')
            self.consume('LPAREN')
            cond = self.expr()
            self.consume('RPAREN')
            self.consume('LBRACE')
            body = self.block()
            self.consume('RBRACE')
            return While(cond, body)
        elif tok.type == 'RETURN':
            self.consume('RETURN')
            expr = self.expr()
            self.consume('SEMI')
            return Return(expr)
        else:
            self.error = f"Unexpected token {tok.type}"
            raise Exception(self.error)

    def block(self):
        stmts = []
        while self.peek() and self.peek().type != 'RBRACE':
            s = self.statement()
            if s: stmts.append(s)
        return Block(stmts)

    def expr(self):
        left = self.term()
        while self.peek() and self.peek().type in ('PLUS', 'MINUS', 'EQ', 'NEQ', 'LT', 'GT', 'LE', 'GE'):
            op = self.consume().value
            right = self.term()
            left = BinOp(op, left, right)
        return left

    def term(self):
        left = self.factor()
        while self.peek() and self.peek().type in ('TIMES', 'DIVIDE'):
            op = self.consume().value
            right = self.factor()
            left = BinOp(op, left, right)
        return left

    def factor(self):
        tok = self.peek()
        if tok.type == 'NUMBER':
            self.consume('NUMBER')
            return Number(tok.value)
        elif tok.type == 'ID':
            self.consume('ID')
            return Var(tok.value)
        elif tok.type == 'LPAREN':
            self.consume('LPAREN')
            e = self.expr()
            self.consume('RPAREN')
            return e
        else:
            raise Exception(f"Unexpected token {tok.type}")