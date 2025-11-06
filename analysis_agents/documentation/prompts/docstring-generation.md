# Docstring Generation Prompt

Prompt for generating missing docstrings.

## Prompt

```
You are a technical writer. Generate comprehensive docstrings for the following code:

Code:
{code_block}

Style: {style} (Google, NumPy, or Sphinx)

Generate:
1. Module-level docstring
2. Class docstrings with attributes
3. Function docstrings with:
   - Description
   - Parameters (types and descriptions)
   - Returns (type and description)
   - Raises (exceptions)
   - Examples (usage examples)

Follow PEP 257 conventions and {style} format.

Provide complete, ready-to-use docstrings.
```

## Example Styles

### Google Style
```python
def function_name(param1: str, param2: int) -> bool:
    """Short description.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When invalid input
        
    Example:
        >>> function_name("test", 42)
        True
    """
```

### NumPy Style
```python
def function_name(param1: str, param2: int) -> bool:
    """Short description.
    
    Longer description if needed.
    
    Parameters
    ----------
    param1 : str
        Description of param1
    param2 : int
        Description of param2
        
    Returns
    -------
    bool
        Description of return value
        
    Raises
    ------
    ValueError
        When invalid input
        
    Examples
    --------
    >>> function_name("test", 42)
    True
    """
```

