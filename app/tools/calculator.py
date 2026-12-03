
import ast
import operator


# Only allow these mathematical operations.
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def safe_calculate(expression: str):
    """
    Safely evaluate a mathematical expression.
    Arbitrary Python code is not executed.
    """

    if len(expression) > 100:
        raise ValueError("Expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError:
        raise ValueError("Invalid mathematical expression.")

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if (
                isinstance(node.value, bool)
                or not isinstance(node.value, (int, float))
            ):
                raise ValueError("Only numbers are allowed.")

            return node.value

        if isinstance(node, ast.BinOp):

            operation = ALLOWED_OPERATORS.get(
                type(node.op)
            )

            if operation is None:
                raise ValueError("Operation not allowed.")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent is too large.")

            result = operation(left, right)

            if isinstance(result, (int, float)):
                if abs(result) > 1e100:
                    raise ValueError("Result is too large.")

            return result

        if isinstance(node, ast.UnaryOp):

            operation = ALLOWED_OPERATORS.get(
                type(node.op)
            )

            if operation is None:
                raise ValueError("Operation not allowed.")

            return operation(evaluate(node.operand))

        raise ValueError("Invalid mathematical expression.")

    return evaluate(tree)


def calculate(expression: str):
    """
    Calculator tool used by the AI agent.
    """

    try:
        result = safe_calculate(expression)

        return {
            "success": True,
            "expression": expression,
            "result": result
        }

    except (ValueError, ZeroDivisionError, OverflowError) as exc:

        return {
            "success": False,
            "expression": expression,
            "error": str(exc)
        }
