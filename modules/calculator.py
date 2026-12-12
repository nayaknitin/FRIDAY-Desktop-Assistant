import ast
import math
import operator
import re

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow,
       ast.FloorDiv: operator.floordiv}

def calculate(expression):
    expression = expression.lower().replace('×', '*').replace('÷', '/').replace('^', '**')
    for word, symbol in [('multiplied by','*'), ('divided by','/'), ('times','*'), ('plus','+'), ('minus','-')]:
        expression = re.sub(r'\b' + word + r'\b', symbol, expression)
    expression = expression.strip().rstrip('?').strip()
    if len(expression) > 120:
        raise ValueError('Expression is too long.')
    def evaluate(node, depth=0):
        if depth > 20:
            raise ValueError('Expression is too complex.')
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = node.value
        elif isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            value = evaluate(node.operand, depth+1) * (-1 if isinstance(node.op, ast.USub) else 1)
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            a, b = evaluate(node.left, depth+1), evaluate(node.right, depth+1)
            if isinstance(node.op, ast.Pow) and abs(b) > 12:
                raise ValueError('Exponent exceeds the supported limit.')
            value = OPS[type(node.op)](a, b)
        else:
            raise ValueError('Only basic arithmetic is supported.')
        if type(value) not in (int, float) or abs(value) > 10**15 or not math.isfinite(value):
            raise ValueError('Result exceeds the supported range.')
        return value
    return evaluate(ast.parse(expression, mode='eval').body)
