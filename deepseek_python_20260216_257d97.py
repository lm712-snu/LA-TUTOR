# backend/utils/latex_renderer.py
import re

def render_latex(text: str) -> str:
    """Ensure LaTeX is properly formatted"""
    # Ensure display equations have $$ delimiters
    text = re.sub(r'\\\[(.*?)\\\]', r'$$\1$$', text, flags=re.DOTALL)
    text = re.sub(r'\\\((.*?)\\\)', r'$\1$', text, flags=re.DOTALL)
    
    # Fix common LaTeX commands
    text = text.replace(r'\mathbb{R}', 'ℝ')
    text = text.replace(r'\cdot', '·')
    text = text.replace(r'\ldots', '...')
    text = text.replace(r'\cdots', '···')
    
    return text