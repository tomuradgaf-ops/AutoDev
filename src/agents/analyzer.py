"""
Code Analyzer Agent - Deep analysis of code structure and quality
Makes 3-5 API calls per file
"""

from typing import Dict, List


class CodeAnalyzerAgent:
    """
    Analyzes code for structure, patterns, and quality metrics
    Each file analysis = 3-5 API calls (high token consumption)
    """
    
    name = "CodeAnalyzer"
    
    def __init__(self, client):
        self.client = client
    
    async def process(self, code: str, language: str, filename: str) -> Dict:
        """Process a single file - makes multiple API calls"""
        
        results = {
            'filename': filename,
            'language': language,
            'analyses': [],
            'metrics': {},
            'issues': []
        }
        
        # API Call 1: Structure Analysis
        structure_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Analyze the structure of this {language} code:\n```{language}\n{code[:3000]}\n```\n\nIdentify classes, functions, imports, and overall structure."
            }],
            system_prompt="You are a code structure analyst. Provide detailed structural analysis.",
            model="reasoning"
        )
        
        if structure_response.success:
            results['analyses'].append({
                'type': 'structure',
                'content': structure_response.content
            })
        
        # API Call 2: Complexity Analysis
        complexity_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Analyze the complexity of this {language} code:\n```{language}\n{code[:3000]}\n```\n\nRate complexity (1-10) and identify complex functions."
            }],
            system_prompt="You are a code complexity analyst. Be specific about complexity hotspots.",
            model="reasoning"
        )
        
        if complexity_response.success:
            results['analyses'].append({
                'type': 'complexity',
                'content': complexity_response.content
            })
        
        # API Call 3: Dependency Analysis
        dep_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Analyze dependencies and imports in this {language} code:\n```{language}\n{code[:2000]}\n```\n\nList external dependencies and internal references."
            }],
            system_prompt="You are a dependency analyst. Identify all dependencies.",
            model="reasoning"
        )
        
        if dep_response.success:
            results['analyses'].append({
                'type': 'dependencies',
                'content': dep_response.content
            })
        
        # API Call 4: Pattern Detection
        pattern_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Identify design patterns in this {language} code:\n```{language}\n{code[:2500]}\n```\n\nList all patterns found (GoF, architectural, etc.)."
            }],
            system_prompt="You are a design pattern expert. Identify all patterns.",
            model="reasoning"
        )
        
        if pattern_response.success:
            results['analyses'].append({
                'type': 'patterns',
                'content': pattern_response.content
            })
        
        # Calculate metrics
        lines = code.splitlines()
        results['metrics'] = {
            'total_lines': len(lines),
            'code_lines': len([l for l in lines if l.strip() and not l.strip().startswith('#')]),
            'comment_lines': len([l for l in lines if l.strip().startswith('#') or l.strip().startswith('//')]),
            'blank_lines': len([l for l in lines if not l.strip()]),
        }
        
        return results
