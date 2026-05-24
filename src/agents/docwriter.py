"""
Doc Writer Agent - Generate comprehensive documentation
Makes 3-4 API calls per file
"""

from typing import Dict


class DocWriterAgent:
    """
    Generates comprehensive documentation for code
    Each file = 3-4 API calls (moderate-high token consumption)
    """
    
    name = "DocWriter"
    
    def __init__(self, client):
        self.client = client
    
    async def process(self, code: str, language: str, filename: str) -> Dict:
        """Generate documentation for a file - makes multiple API calls"""
        
        results = {
            'filename': filename,
            'language': language,
            'docs_generated': 0,
            'documentation': [],
        }
        
        # API Call 1: Generate function/class docstrings
        docstring_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Generate comprehensive docstrings for all functions/classes in this {language} code:\n```{language}\n{code[:4000]}\n```\n\nUse standard format (JSDoc/Google style/docstrings)."
            }],
            system_prompt=f"You are a technical documentation expert for {language}.",
            model="reasoning",
            max_tokens=2000
        )
        
        if docstring_response.success:
            results['documentation'].append({
                'type': 'docstrings',
                'content': docstring_response.content
            })
            results['docs_generated'] += 1
        
        # API Call 2: Generate README for module
        readme_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Generate a README section for this {language} module:\n```{language}\n{code[:3500]}\n```\n\nInclude overview, usage examples, and API reference."
            }],
            system_prompt="You write clear, developer-friendly documentation.",
            model="reasoning"
        )
        
        if readme_response.success:
            results['documentation'].append({
                'type': 'readme',
                'content': readme_response.content
            })
            results['docs_generated'] += 1
        
        # API Call 3: Generate API reference
        api_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Generate API reference documentation for this {language} code:\n```{language}\n{code[:4000]}\n```\n\nInclude parameters, return types, and examples."
            }],
            system_prompt="You create precise API documentation.",
            model="reasoning",
            max_tokens=2500
        )
        
        if api_response.success:
            results['documentation'].append({
                'type': 'api_reference',
                'content': api_response.content
            })
            results['docs_generated'] += 1
        
        # API Call 4: Generate changelog entry
        changelog_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Generate a changelog entry for this {language} code:\n```{language}\n{code[:2000]}\n```"
            }],
            system_prompt="You write concise changelog entries.",
            model="reasoning"
        )
        
        if changelog_response.success:
            results['documentation'].append({
                'type': 'changelog',
                'content': changelog_response.content
            })
        
        return results
