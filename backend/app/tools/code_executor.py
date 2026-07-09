"""
Code Execution Tool — Safely run Python code in a sandboxed environment.
"""
import io
import sys
import traceback
import ast


def execute_python(code: str) -> str:
    """Execute Python code safely and return stdout output."""
    # Security: Parse and validate AST
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"Syntax Error: {str(e)}"

    # Check for dangerous constructs
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            # Only allow safe imports
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name not in _ALLOWED_IMPORTS:
                        return f"Error: Import '{alias.name}' is not allowed for safety."
            elif isinstance(node, ast.ImportFrom):
                if node.module and node.module.split('.')[0] not in _ALLOWED_IMPORTS:
                    return f"Error: Import from '{node.module}' is not allowed."

    # Execute in restricted environment
    old_stdout = sys.stdout
    sys.stdout = captured = io.StringIO()

    safe_globals = {
        "__builtins__": {
            "print": print, "len": len, "range": range, "int": int,
            "float": float, "str": str, "list": list, "dict": dict,
            "tuple": tuple, "set": set, "bool": bool, "abs": abs,
            "min": min, "max": max, "sum": sum, "sorted": sorted,
            "enumerate": enumerate, "zip": zip, "map": map, "filter": filter,
            "round": round, "type": type, "isinstance": isinstance,
            "len": len, "range": range, "True": True, "False": False, "None": None,
            "Exception": Exception, "ValueError": ValueError, "TypeError": TypeError,
        }
    }
    safe_locals = {}

    try:
        exec(code, safe_globals, safe_locals)
        output = captured.getvalue()
        return output if output.strip() else "Code executed successfully (no output)."
    except Exception as e:
        return f"Error: {type(e).__name__}: {str(e)}"
    finally:
        sys.stdout = old_stdout


_ALLOWED_IMPORTS = {
    "math", "json", "datetime", "collections", "itertools",
    "random", "statistics", "re", "string", "functools", "operator",
    "decimal", "fractions", "hashlib", "base64", "uuid",
}
