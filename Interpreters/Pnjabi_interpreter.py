# Punjabi Language Interpreter

import re

# -----------------------------
# Token and Lexer
# -----------------------------
class Token:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)})"

class Lexer:
    token_specification = [
        ('NUMBER',     r'\d+'),
        ('STRING',     r'".*?"'),
        ('RELOP',      r'vadda|chhota|barabar'),
        ('LOGIC',      r'aur|ya'),
        ('COMMA',      r','),
        ('IDENTIFIER', r'[a-zA-Z_][a-zA-Z0-9_]*'),
        ('ASSIGN',     r'='),
        ('OP',         r'[+\-*/]'),
        ('LPAREN',     r'\('),
        ('RPAREN',     r'\)'),
        ('LBRACE',     r'\{'),
        ('RBRACE',     r'\}'),
        ('NEWLINE',    r'\n'),
        ('SKIP',       r'[ \t]+'),
        ('MISMATCH',   r'.'),
    ]

    keywords = {
        'je': 'IF', 'varna': 'ELSE', 'tak': 'WHILE',
        'chalao': 'PRINT', 'puchho': 'INPUT', 'number': 'CASTNUM',
        'kamm': 'FUNC', 'wapas': 'RETURN'
    }

    def __init__(self, code):
        self.code = code
        self.tokens = []

    def tokenize(self):
        tok_regex = '|'.join(f'(?P<{name}>{regex})' for name, regex in self.token_specification)
        for mo in re.finditer(tok_regex, self.code):
            kind = mo.lastgroup
            value = mo.group()
            if kind == 'NUMBER':
                self.tokens.append(Token('NUMBER', int(value)))
            elif kind == 'STRING':
                self.tokens.append(Token('STRING', value.strip('"')))
            elif kind == 'RELOP':
                self.tokens.append(Token('RELOP', {'vadda': '>', 'chhota': '<', 'barabar': '=='}[value]))
            elif kind == 'LOGIC':
                self.tokens.append(Token('LOGIC', {'aur': 'and', 'ya': 'or'}[value]))
            elif kind == 'COMMA':
                self.tokens.append(Token('COMMA', value))
            elif kind == 'IDENTIFIER':
                self.tokens.append(Token(self.keywords.get(value, 'IDENTIFIER'), value))
            elif kind in {'ASSIGN', 'OP', 'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE'}:
                self.tokens.append(Token(kind, value))
            elif kind in {'NEWLINE', 'SKIP'}:
                continue
            elif kind == 'MISMATCH':
                raise SyntaxError(f'Unexpected character: {value}')
        return self.tokens

# -----------------------------
# AST Nodes
# -----------------------------
class ASTNode: pass
class Program(ASTNode):
    def __init__(self, statements): self.statements = statements
class Print(ASTNode):
    def __init__(self, expr): self.expr = expr
class Assign(ASTNode):
    def __init__(self, name, expr): self.name = name; self.expr = expr
class BinOp(ASTNode):
    def __init__(self, left, op, right): self.left = left; self.op = op; self.right = right
class Var(ASTNode):
    def __init__(self, name): self.name = name
class Num(ASTNode):
    def __init__(self, value): self.value = value
class Str(ASTNode):
    def __init__(self, value): self.value = value
class Input(ASTNode):
    def __init__(self, prompt=None): self.prompt = prompt
class CastNum(ASTNode):
    def __init__(self, expr): self.expr = expr
class While(ASTNode):
    def __init__(self, condition, body): self.condition = condition; self.body = body
class If(ASTNode):
    def __init__(self, condition, then_branch, else_branch=None):
        self.condition = condition; self.then_branch = then_branch; self.else_branch = else_branch

# -----------------------------
# Parser
# -----------------------------
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else Token('EOF', None)

    def consume(self, expected_type=None):
        token = self.peek()
        if expected_type and token.type != expected_type:
            raise SyntaxError(f"Expected {expected_type}, got {token.type}")
        self.pos += 1
        return token

    def parse(self):
        statements = []
        while self.peek().type != 'EOF':
            statements.append(self.statement())
        return Program(statements)

    def statement(self):
        tok = self.peek()
        if tok.type == 'PRINT':
            self.consume('PRINT')
            self.consume('LPAREN')
            expr = self.expression()
            self.consume('RPAREN')
            return Print(expr)
        elif tok.type == 'IDENTIFIER':
            name = self.consume('IDENTIFIER').value
            self.consume('ASSIGN')
            expr = self.expression()
            return Assign(name, expr)
        elif tok.type == 'WHILE':
            self.consume('WHILE')
            self.consume('LPAREN')
            condition = self.expression()
            self.consume('RPAREN')
            self.consume('LBRACE')
            body = []
            while self.peek().type != 'RBRACE':
                body.append(self.statement())
            self.consume('RBRACE')
            return While(condition, body)
        elif tok.type == 'IF':
            self.consume('IF')
            self.consume('LPAREN')
            condition = self.expression()
            self.consume('RPAREN')
            self.consume('LBRACE')
            then_branch = []
            while self.peek().type != 'RBRACE':
                then_branch.append(self.statement())
            self.consume('RBRACE')
            else_branch = None
            if self.peek().type == 'ELSE':
                self.consume('ELSE')
                self.consume('LBRACE')
                else_branch = []
                while self.peek().type != 'RBRACE':
                    else_branch.append(self.statement())
                self.consume('RBRACE')
            return If(condition, then_branch, else_branch)
        else:
            raise SyntaxError(f"Unexpected token: {tok.type}")

    def expression(self):
        left = self.term()
        while self.peek().type in ('RELOP', 'LOGIC', 'OP'):
            op_tok = self.consume()
            right = self.term()
            left = BinOp(left, op_tok.value, right)
        return left

    def term(self):
        tok = self.peek()
        if tok.type == 'NUMBER':
            return Num(self.consume('NUMBER').value)
        elif tok.type == 'STRING':
            return Str(self.consume('STRING').value)
        elif tok.type == 'INPUT':
            self.consume('INPUT')
            if self.peek().type == 'LPAREN':
                self.consume('LPAREN')
                if self.peek().type != 'RPAREN':
                    prompt = self.expression()
                else:
                    prompt = None
                self.consume('RPAREN')
                return Input(prompt)
            return Input()
        elif tok.type == 'CASTNUM':
            self.consume('CASTNUM')
            self.consume('LPAREN')
            expr = self.expression()
            self.consume('RPAREN')
            return CastNum(expr)
        elif tok.type == 'IDENTIFIER':
            return Var(self.consume('IDENTIFIER').value)
        elif tok.type == 'LPAREN':
            self.consume('LPAREN')
            expr = self.expression()
            self.consume('RPAREN')
            return expr
        else:
            raise SyntaxError(f"Unexpected token in term: {tok.type}")

# -----------------------------
# Interpreter
# -----------------------------
class Interpreter:
    def __init__(self):
        self.env = {}

    def eval(self, node):
        if isinstance(node, Program):
            for stmt in node.statements:
                self.eval(stmt)
        elif isinstance(node, Print):
            print(self.eval(node.expr))
        elif isinstance(node, Assign):
            self.env[node.name] = self.eval(node.expr)
        elif isinstance(node, Var):
            return self.env.get(node.name, 0)
        elif isinstance(node, Num):
            return node.value
        elif isinstance(node, Str):
            return node.value
        elif isinstance(node, BinOp):
            left = self.eval(node.left)
            right = self.eval(node.right)
            if node.op == '+':
                if isinstance(left, str) or isinstance(right, str):
                    return str(left) + str(right)
                return left + right
            elif node.op == '-':
                return left - right
            elif node.op == '*':
                return left * right
            elif node.op == '/':
                return left / right
            elif node.op in ('>', '<', '=='):
                return eval(f"{repr(left)} {node.op} {repr(right)}")
            elif node.op == 'and':
                return left and right
            elif node.op == 'or':
                return left or right
        elif isinstance(node, Input):
            if node.prompt:
                return input(self.eval(node.prompt))
            return input()
        elif isinstance(node, CastNum):
            return int(self.eval(node.expr))
        elif isinstance(node, While):
            while self.eval(node.condition):
                for stmt in node.body:
                    self.eval(stmt)
        elif isinstance(node, If):
            if self.eval(node.condition):
                for stmt in node.then_branch:
                    self.eval(stmt)
            elif node.else_branch:
                for stmt in node.else_branch:
                    self.eval(stmt)
