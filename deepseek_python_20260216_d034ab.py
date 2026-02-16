# backend/agents/visualization_agent.py
from typing import List, Dict, Any
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json

class VisualizationAgent:
    def __init__(self):
        self.supported_types = ['2d', '3d', 'heatmap', 'contour', 'surface']
    
    async def generate_visualizations(self, query: str, math_response: Dict) -> List[Dict]:
        """Generate visualizations based on the math concept"""
        concept = math_response.get('concept_type', 'general')
        
        if concept == 'vector':
            return [await self._create_vector_visualization()]
        elif concept == 'matrix':
            return [await self._create_matrix_visualization()]
        elif concept == 'eigenvalue':
            return [await self._create_eigenvalue_visualization()]
        elif concept == 'transformation':
            return [await self._create_transformation_visualization()]
        
        return []
    
    async def _create_vector_visualization(self) -> Dict:
        """Create 3D vector visualization"""
        # Create sample vectors
        vectors = [
            {'coords': [1, 2, 3], 'color': 'red', 'name': 'v'},
            {'coords': [2, 1, 1], 'color': 'blue', 'name': 'w'}
        ]
        
        fig = go.Figure()
        
        # Add vectors
        for v in vectors:
            fig.add_trace(go.Scatter3d(
                x=[0, v['coords'][0]],
                y=[0, v['coords'][1]],
                z=[0, v['coords'][2]],
                mode='lines+markers',
                line=dict(color=v['color'], width=5),
                marker=dict(size=5),
                name=f"Vector {v['name']}"
            ))
        
        fig.update_layout(
            scene=dict(
                xaxis_title='X',
                yaxis_title='Y',
                zaxis_title='Z',
                aspectmode='cube'
            ),
            title="3D Vector Visualization",
            showlegend=True
        )
        
        return {
            'type': 'plotly',
            'data': fig.to_json(),
            'caption': 'Interactive 3D vectors in ℝ³'
        }
    
    async def _create_matrix_visualization(self) -> Dict:
        """Create matrix heatmap visualization"""
        # Create sample matrix
        matrix = np.random.randn(5, 5)
        
        fig = go.Figure(data=go.Heatmap(
            z=matrix,
            colorscale='Viridis',
            text=np.round(matrix, 2),
            texttemplate='%{text}',
            textfont={"size": 10}
        ))
        
        fig.update_layout(
            title="Matrix Visualization (Heatmap)",
            xaxis_title="Column",
            yaxis_title="Row"
        )
        
        return {
            'type': 'plotly',
            'data': fig.to_json(),
            'caption': 'Interactive matrix heatmap showing values'
        }
    
    async def _create_eigenvalue_visualization(self) -> Dict:
        """Create eigenvalue/vector visualization"""
        # Create transformation visualization
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=("Original Vectors", "After Transformation"),
            specs=[[{'type': 'scatter3d'}, {'type': 'scatter3d'}]]
        )
        
        # Add visualization logic here
        
        return {
            'type': 'plotly',
            'data': fig.to_json(),
            'caption': 'Visualizing eigenvalues through transformation'
        }
    
    async def _create_transformation_visualization(self) -> Dict:
        """Create linear transformation visualization"""
        # Create grid transformation
        return {
            'type': 'plotly',
            'data': '{}',  # Would contain actual figure data
            'caption': 'Linear transformation visualization'
        }