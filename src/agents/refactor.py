"""
Refactor Agent - Suggest and apply code improvements
Makes 4-6 API calls per file
"""

from typing import Dict


class RefactorAgent:
    """
    Suggests and applies code refactoring improvements
    Each file = 4-6 API calls (high token consumption)
    """
    
    name = "RefactorAgent"
    
    def __init__(self, client):
        self.client = client
    
    async def process(self, code: str, language: str, filename: str) -> Dict:
        """Analyze and suggest refactoring - makes multiple API calls"""
        
        results = {
            'filename': filename,
            'language': language,
            'suggestions': [],
            'refactored_code': None,
            'improvements': []
        }
        
        # API Call 1: Identify refactoring opportunities
        identify_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Identify refactoring opportunities in this {language} code:\n```{language}\n{code[:4000]}\n```\n\nList specific improvements with priority."
            }],
            system_prompt="You are a code refactoring expert. Be specific and actionable.",
            model="reasoning"
        )
        
        if identify_response.success:
            results['suggestions'].append({
                'type': 'opportunities',
                'content': identify_response.content
            })
        
        # API Call 2: Apply SOLID principles
        solid_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Refactor this {language} code to follow SOLID principles:\n```{language}\n{code[:3500]}\n```\n\nProvide the refactored code."
            }],
            system_prompt="You apply SOLID principles expertly. Provide refactored code.",
            model="reasoning",
            max_tokens=3000
        )
        
        if solid_response.success:
            results['suggestions'].append({
                'type': 'solid_refactor',
                'content': solid_response.content
            })
        
        # API Call 3: Remove code duplication
        dedup_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Find and eliminate code duplication in this {language} code:\n```{language}\n{code[:3500]}\n```\n\nShow the deduplicated version."
            }],
            system_prompt="You specialize in DRY (Don't Repeat Yourself) principle.",
            model="reasoning"
        )
        
        if dedup_response.success:
            results['suggestions'].append({
                'type': 'deduplication',
                'content': dedup_response.content
            })
        
        # API Call 4: Performance optimization
        perf_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Optimize performance of this {language} code:\n```{language}\n{code[:3500]}\n```\n\nProvide optimized version with explanations."
            }],
            system_prompt="You are a performance optimization expert.",
            model="reasoning"
        )
        
        if perf_response.success:
            results['suggestions'].append({
                'type': 'performance_optimization',
                'content': perf_response.content
            })
        
        # API Call 5: Modernize code
        modern_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Modernize this {language} code with latest features/patterns:\n```{language}\n{code[:3000]}\n```"
            }],
            system_prompt=f"You use the latest {language} features and modern patterns.",
            model="reasoning"
        )
        
        if modern_response.success:
            results['suggestions'].append({
                'type': 'modernization',
                'content': modern_response.content
            })
        
        return results
