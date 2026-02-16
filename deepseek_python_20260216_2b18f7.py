# backend/agents/math_agent.py
from typing import Dict, Any, List
import openai
from config import settings
import json

class MathAgent:
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.system_prompt = """You are a specialized Linear Algebra Math LLM that explains concepts in n-dimensions.

**CRITICAL RULES:**
1. EVERY mathematical expression MUST be in LaTeX format with $$ for display equations and $ for inline
2. Always explain concepts in terms of n-dimensions first, then give examples
3. Include both algebraic and geometric interpretations

**Response Format:**
{
    "content": "Your explanation with LaTeX",
    "dimensions": "n or specific number",
    "concept_type": "vector|matrix|eigenvalue|transformation|etc",
    "key_points": ["point1", "point2"],
    "visualization_hints": {"type": "3d|2d|nd", "elements": [...]}
}"""
    
    async def analyze_intent(self, message: str) -> Dict[str, Any]:
        """Analyze the user's intent"""
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Analyze the math query intent. Return JSON with: concept_type, needs_visualization (bool), needs_code (bool), needs_interaction (bool), dimension_focus (str)"},
                {"role": "user", "content": message}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    
    async def generate_explanation(
        self, 
        message: str, 
        intent: Dict[str, Any],
        history: List[Dict]
    ) -> Dict[str, Any]:
        """Generate mathematical explanation"""
        messages = [
            {"role": "system", "content": self.system_prompt},
            *[{"role": h["role"], "content": h["content"]} for h in history[-5:]],
            {"role": "user", "content": message}
        ]
        
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            temperature=0.3,
            max_tokens=2000
        )
        
        # Parse response or wrap in expected format
        content = response.choices[0].message.content
        
        return {
            "content": content,
            "dimensions": intent.get("dimension_focus", "n"),
            "concept_type": intent.get("concept_type", "general")
        }
    
    async def generate_suggestions(self, message: str, history: List[Dict]) -> List[str]:
        """Generate follow-up suggestions"""
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Generate 3 follow-up questions the user might ask next. Return as JSON array of strings."},
                {"role": "user", "content": f"Based on this conversation: {history[-2:]}, suggest next questions"}
            ],
            temperature=0.5
        )
        try:
            return json.loads(response.choices[0].message.content)
        except:
            return [
                "Can you explain that with an example in ℝ³?",
                "How does this generalize to higher dimensions?",
                "Show me a visualization of this concept"
            ]