# backend/agents/orchestrator.py
from typing import AsyncGenerator, Dict, Any, List
import asyncio
from datetime import datetime
import json

from agents.math_agent import MathAgent
from agents.visualization_agent import VisualizationAgent
from agents.code_agent import CodeAgent
from agents.validation_agent import ValidationAgent
from models.schemas import AgentResponse, ChatResponse
from utils.latex_renderer import render_latex

class MathOrchestrator:
    def __init__(self):
        self.math_agent = MathAgent()
        self.visualization_agent = VisualizationAgent()
        self.code_agent = CodeAgent()
        self.validation_agent = ValidationAgent()
        self.sessions = {}
    
    async def process_message(
        self,
        message: str,
        session_id: str,
        context: Dict[str, Any] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Process message through multiple agents"""
        
        # Initialize session if needed
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                'history': [],
                'context': context or {}
            }
        
        # Add to history
        self.sessions[session_id]['history'].append({
            'role': 'user',
            'content': message,
            'timestamp': datetime.now().isoformat()
        })
        
        # Step 1: Analyze query intent
        yield {'type': 'status', 'content': '🔍 Analyzing your question...'}
        intent_analysis = await self.math_agent.analyze_intent(message)
        
        # Step 2: Validate mathematical correctness
        yield {'type': 'status', 'content': '✅ Validating mathematical concepts...'}
        validation = await self.validation_agent.validate_concept(
            message, 
            intent_analysis
        )
        
        if not validation['is_valid']:
            yield {
                'type': 'error',
                'content': validation['message']
            }
            return
        
        # Step 3: Generate mathematical explanation
        yield {'type': 'status', 'content': '📐 Generating mathematical explanation...'}
        math_response = await self.math_agent.generate_explanation(
            message,
            intent_analysis,
            self.sessions[session_id]['history']
        )
        
        # Render LaTeX
        rendered_math = render_latex(math_response['content'])
        yield {
            'type': 'math',
            'content': rendered_math,
            'dimensions': math_response.get('dimensions', 'n')
        }
        
        # Step 4: Generate visualizations if needed
        if intent_analysis.get('needs_visualization'):
            yield {'type': 'status', 'content': '🎨 Creating visualizations...'}
            visualizations = await self.visualization_agent.generate_visualizations(
                message,
                math_response
            )
            
            for viz in visualizations:
                yield {
                    'type': 'visualization',
                    'content': viz
                }
        
        # Step 5: Generate code examples if needed
        if intent_analysis.get('needs_code'):
            yield {'type': 'status', 'content': '💻 Generating code examples...'}
            code_examples = await self.code_agent.generate_code(
                message,
                math_response
            )
            
            for code in code_examples:
                yield {
                    'type': 'code',
                    'content': code
                }
        
        # Step 6: Generate interactive elements
        if intent_analysis.get('needs_interaction'):
            yield {
                'type': 'interactive',
                'content': await self._create_interactive_element(
                    intent_analysis,
                    math_response
                )
            }
        
        # Step 7: Summary and next steps
        yield {
            'type': 'suggestions',
            'content': await self.math_agent.generate_suggestions(
                message,
                self.sessions[session_id]['history']
            )
        }
        
        # Update session
        self.sessions[session_id]['history'].append({
            'role': 'assistant',
            'content': math_response['content'],
            'timestamp': datetime.now().isoformat()
        })
    
    async def _create_interactive_element(self, intent: Dict, math_response: Dict) -> Dict:
        """Create interactive elements like sliders, 3D controls, etc."""
        element_type = intent.get('interaction_type', 'slider')
        
        if element_type == '3d_rotation':
            return {
                'type': '3d_viewer',
                'data': {
                    'matrix': math_response.get('matrix', [[1,0,0],[0,1,0],[0,0,1]]),
                    'vectors': math_response.get('vectors', [])
                }
            }
        elif element_type == 'dimension_slider':
            return {
                'type': 'dimension_control',
                'min': 2,
                'max': 10,
                'default': 3,
                'concept': intent.get('concept', 'vector')
            }
        
        return {'type': 'basic', 'content': 'Interactive element'}