import re
import numexpr as ne
import logging

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

# --- 1.1. Input schema for the calculator, defined with Pydantic ---
class CalculatorInput(BaseModel):
    """Input schema for the Calculator tool."""
    expression: str = Field(
        description="The mathematical expression to evaluate, for example: '2 + 2 * 3'. "
                    "Must be a valid numerical expression."
    )

# --- 1.2. 'calculator' tool function ---
def Calculator(expression: str) -> str:
    """
    Evaluates a simple mathematical expression and returns the result.
    """

    logger.info(f"Tool 'calculator' called with the expression: '{expression}'")
    try:
        result = str(ne.evaluate(expression))
        logger.info(f"Result of the expression '{expression}': {result}")
        return result
    except SyntaxError:
        logger.error(f"Syntax error in the expression '{expression}'.")
        return "Syntax error: the mathematical expression is malformed."
    except ZeroDivisionError:
        logger.error(f"Error: division by zero in the expression '{expression}'.")
        return "Math error: division by zero."
    except Exception as e:
        logger.error(f"Unexpected error while evaluating the expression '{expression}': {e}")
        return f"Calculation error: {e}"
