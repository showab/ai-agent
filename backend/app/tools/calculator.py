"""
Calculator Tool — Safe math evaluation for the AI agent.
"""
import math
import re


def calculate(expression: str) -> str:
    """Evaluate a mathematical expression safely and return the result."""
    # Allow only safe characters
    if not re.match(r'^[\d\s+\-*/().,%^eEsqrtanpilog\d]+$', expression):
        return "Error: Invalid characters in expression. Only digits, operators (+, -, *, /, %, ^, **), parentheses, and math functions are allowed."

    # Replace ^ with ** for power
    safe_expr = expression.replace('^', '**')

    # Build safe namespace
    safe_dict = {
        'abs': abs, 'round': round, 'min': min, 'max': max,
        'sqrt': math.sqrt, 'sin': math.sin, 'cos': math.cos,
        'tan': math.tan, 'log': math.log, 'log10': math.log10,
        'log2': math.log2, 'exp': math.exp, 'pi': math.pi,
        'e': math.e, 'pow': math.pow, 'ceil': math.ceil,
        'floor': math.floor, 'factorial': math.factorial,
        'degrees': math.degrees, 'radians': math.radians,
        'int': int, 'float': float,
    }

    try:
        # Use eval with restricted globals
        result = eval(safe_expr, {"__builtins__": {}}, safe_dict)
        if isinstance(result, float):
            result = round(result, 10)
        return f"Result: {result}"
    except ZeroDivisionError:
        return "Error: Division by zero"
    except Exception as e:
        return f"Error: {str(e)}"
