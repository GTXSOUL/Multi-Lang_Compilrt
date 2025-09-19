# Ancient Greek-Themed Language Interpreter (Same Grammar as Punjabi Language)

import re

# ===========================
# Lexer
# ===========================

TOKEN_REGEX = [
    ('NUMBER',   r'\d+'),
    ('STRING',   r'"[^"]*"'),
    ('IDENT',    r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('EQ',       r'=='),
    ('NE',       r'!='),
    ('LE',       r'<='),
    ('GE',       r'>='),
    ('LT',       r'<'),
    ('GT',       r'>'),
    ('ASSIGN',   r'='),
    ('PLUS',     r'\+'),
    ('MINUS',    r'-'),
    ('TIMES',    r'\*'),
    ('DIVIDE',   r'/'),
    ('LPAREN',   r'\('),
    ('RPAREN',   r'\)'),
    ('LBRACE',   r'\{'),
    ('RBRACE',   r'\}'),
    ('SEMICOLON',r';'),
    ('NEWLINE',  r'\n'),
    ('SKIP',     r'[ \t]+'),
    ('MISMATCH', r'.'),
]

KEYWORDS = {
    'grapse': 'PRINT',
    'ean': 'IF',
    'alliws': 'ELSE',
    'osou': 'WHILE',
    'alethes': 'TRUE',
    'pseudos': 'FALSE',
    'diakopi': 'BREAK',
    'trekse': 'RUN',
    'thete': 'SET',
    'diavaze': 'INPUT'
}

class Token:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value
    def __repr__(self):
        return f'Token({self.type}, {repr(self.value)})'

def greek_lexer(code):
    tokens = []
    pos = 0
    while pos < len(code):
        match = None
        for tok_type, regex in TOKEN_REGEX:
            pattern = re.compile(regex)
            match = pattern.match(code, pos)
            if match:
                text = match.group(0)
                if tok_type == 'IDENT' and text in KEYWORDS:
                    tok_type = KEYWORDS[text]
                if tok_type not in ('SKIP', 'NEWLINE'):
                    tokens.append(Token(tok_type, text))
                pos = match.end()
                break
        if not match:
            raise SyntaxError(f'Unexpected character: {code[pos]}')
    return tokens

# ===========================
# AST Nodes
# ===========================

class ASTNode: pass

class Number(ASTNode):
    def __init__(self, value): self.value = int(value)

class String(ASTNode):
    def __init__(self, value): self.value = value[1:-1]

class Var(ASTNode):
    def __init__(self, name): self.name = name

class BinOp(ASTNode):
    def __init__(self, left, op, right): self.left, self.op, self.right = left, op, right

class Assignment(ASTNode):
    def __init__(self, name, expr): self.name, self.expr = name, expr

class Print(ASTNode):
    def __init__(self, expr): self.expr = expr

class If(ASTNode):
    def __init__(self, cond, then_block, else_block): self.cond, self.then_block, self.else_block = cond, then_block, else_block

class While(ASTNode):
    def __init__(self, cond, block): self.cond, self.block = cond, block

class Break(ASTNode): pass

class Input(ASTNode):
    def __init__(self): pass

class Block(ASTNode):
    def __init__(self, statements): self.statements = statements

# ===========================
# Parser
# ===========================

class Parser:
    def __init__(self, tokens): self.tokens, self.pos = tokens, 0

    def match(self, *token_types):
        if self.pos < len(self.tokens) and self.tokens[self.pos].type in token_types:
            tok = self.tokens[self.pos]
            self.pos += 1
            return tok
        return None

    def peek(self): return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def expect(self, token_type):
        tok = self.match(token_type)
        if not tok:
            raise SyntaxError(f'Expected {token_type}, got {self.peek()}')
        return tok

    def parse(self):
        return self.parse_block()

    def parse_block(self):
        stmts = []
        while self.pos < len(self.tokens):
            stmts.append(self.parse_stmt())
        return Block(stmts)

    def parse_stmt(self):
        tok = self.peek()
        if tok.type == 'PRINT':
            self.match('PRINT')
            expr = self.parse_expr()
            return Print(expr)
        elif tok.type == 'SET':
            self.match('SET')
            name = self.expect('IDENT').value
            self.expect('ASSIGN')
            expr = self.parse_expr()
            return Assignment(name, expr)
        elif tok.type == 'IF':
            self.match('IF')
            cond = self.parse_expr()
            then_block = self.parse_stmt()
            else_block = None
            if self.peek() and self.peek().type == 'ELSE':
                self.match('ELSE')
                else_block = self.parse_stmt()
            return If(cond, then_block, else_block)
        elif tok.type == 'WHILE':
            self.match('WHILE')
            cond = self.parse_expr()
            block = self.parse_stmt()
            return While(cond, block)
        elif tok.type == 'BREAK':
            self.match('BREAK')
            return Break()
        elif tok.type == 'LBRACE':
            self.match('LBRACE')
            stmts = []
            while self.peek() and self.peek().type != 'RBRACE':
                stmts.append(self.parse_stmt())
            self.expect('RBRACE')
            return Block(stmts)
        else:
            raise SyntaxError(f'Unknown statement: {tok}')

    def parse_expr(self):
        left = self.parse_arith()
        while self.peek() and self.peek().type in ('EQ', 'NE', 'LT', 'GT', 'LE', 'GE'):
            op = self.match('EQ', 'NE', 'LT', 'GT', 'LE', 'GE').type
            right = self.parse_arith()
            left = BinOp(left, op, right)
        return left

    def parse_arith(self):
        left = self.parse_term()
        while self.peek() and self.peek().type in ('PLUS', 'MINUS'):
            op = self.match('PLUS', 'MINUS').type
            right = self.parse_term()
            left = BinOp(left, op, right)
        return left

    def parse_term(self):
        tok = self.match('NUMBER', 'STRING', 'IDENT', 'TRUE', 'FALSE', 'INPUT')
        if not tok:
            raise SyntaxError(f'Expected term, got {self.peek()}')
        if tok.type == 'NUMBER':
            return Number(tok.value)
        elif tok.type == 'STRING':
            return String(tok.value)
        elif tok.type == 'TRUE':
            return Number(1)
        elif tok.type == 'FALSE':
            return Number(0)
        elif tok.type == 'IDENT':
            return Var(tok.value)
        elif tok.type == 'INPUT':
            return Input()

# ===========================
# Interpreter
# ===========================

class Interpreter:
    def __init__(self): self.env = {}

    def eval(self, node):
        if isinstance(node, Number): return node.value
        if isinstance(node, String): return node.value
        if isinstance(node, Var): return self.env.get(node.name, '')
        if isinstance(node, Input):
            value = input()
            return int(value) if value.isdigit() else value
        if isinstance(node, BinOp):
            left = self.eval(node.left)
            right = self.eval(node.right)
            if node.op == 'PLUS': return str(left) + str(right) if isinstance(left, str) or isinstance(right, str) else left + right
            if node.op == 'MINUS': return left - right
            if node.op == 'EQ': return int(left == right)
            if node.op == 'NE': return int(left != right)
            if node.op == 'LT': return int(left < right)
            if node.op == 'GT': return int(left > right)
            if node.op == 'LE': return int(left <= right)
            if node.op == 'GE': return int(left >= right)
        if isinstance(node, Assignment):
            val = self.eval(node.expr)
            self.env[node.name] = val
        if isinstance(node, Print):
            print(self.eval(node.expr))
        if isinstance(node, If):
            if self.eval(node.cond):
                return self.eval(node.then_block)
            elif node.else_block:
                return self.eval(node.else_block)
        if isinstance(node, While):
            while self.eval(node.cond):
                result = self.eval(node.block)
                if result == 'BREAK': break
        if isinstance(node, Break):
            return 'BREAK'
        if isinstance(node, Block):
            for stmt in node.statements:
                result = self.eval(stmt)
                if result == 'BREAK': return result

