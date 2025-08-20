import sympy
from latex2sympy2 import latex2sympy
import re


def remove_format_commands(tex_str):
    """
    Remove LaTeX formatting commands (e.g., \left, \right, \!, \, etc.)
    while preserving mathematical symbols (e.g., \int, \infty, etc.).

    Args:
        tex_str (str): The LaTeX string to process.

    Returns:
        str: The LaTeX string with formatting commands removed.

    Example:
        Input: r"2\left(x + y\right) + \quad z"
        Output: "2(x + y) + z"
    """
    # List of letter-based LaTeX commands to remove
    letter_commands = [
        'left', 'right',
        'big', 'Big', 'bigg', 'Bigg',
        'bigl', 'bigr', 'Bigl', 'Bigr', 'biggl', 'biggr', 'Biggl', 'Biggr',
        'rm', 'it', 'bf', 'cal', 'mit',
        'quad', 'qquad'
    ]
    
    # List of symbol-based LaTeX commands to remove
    non_letter_commands = ['!', ',', ':', ';']
    
    # Build regex patterns for commands
    patterns = []
    # Match full word commands (e.g., \left)
    patterns.extend(r'\\' + re.escape(cmd) + r'\b' for cmd in letter_commands)
    # Match single-character commands (e.g., \!)
    patterns.extend(r'\\' + re.escape(cmd) for cmd in non_letter_commands)
    
    # Combine all patterns into a single regex
    pattern = '|'.join(patterns)
    
    # Remove all matching commands from the string
    cleaned_tex_str = re.sub(pattern, '', tex_str)
    
    return cleaned_tex_str


def calculate_expression(expr):
    try:
        # Parse the expression using sympy
        parsed_expr = sympy.sympify(expr)
        # Evaluate the expression
        result = parsed_expr.evalf()
        return result
    except Exception as e:
        return f"Error in calculation: {e}"
def transform_sympy_to_latex(sympy_str):
    expr = sympy.sympify(sympy_str)
    # 使用plain模式，并设置fold_short_pow=False
    return sympy.latex(expr, mode='plain', ln_notation=True, inv_trig_style='full', )
def transform_latex_to_sympy(latex_str):
    return latex2sympy(remove_format_commands(latex_str))
def evaluation_expression_value(expr):
    expr = sympy.sympify(expr)
    return expr.evalf()
def evaluation_expression_analytic(expr):
    expr = sympy.sympify(expr)
    return expr.doit()
def is_integer(expr): # 弃用
    return expr.is_integer
def simpify_expression(expr):
    # expr = r"2\sin\left(x\right)\cos\left(x\right)"
    # expr = r"F(x)=\int_0^{\infty}e^{x}\,dx"
    expr = remove_format_commands(expr)
    expr = latex2sympy(expr)
    print('Expression is ' + str(expr))
    result_of_calc = calculate_expression(expr)
    print(result_of_calc)
    return result_of_calc
