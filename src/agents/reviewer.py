"""
Code Reviewer Agent - Security and quality review
Makes 4-6 API calls per file
"""

from typing import Dict, List


class CodeReviewerAgent:
    """
    Reviews code for security issues, bugs, and quality problems
    Each file review = 4-6 API calls (high token consumption)
    """
    
    name = "CodeReviewer"
    
    def __init__(self, client):
        self.client = client
    
    async def process(self, code: str, language: str, filename: str) -> Dict:
        """Process a single file - makes multiple API calls"""
        
        results = {
            'filename': filename,
            'language': language,
            'reviews': [],
            'issues': [],
            'severity_counts': {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        }
        
        # API Call 1: Security Review
        security_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Perform security review on this {language} code:\n```{language}\n{code[:4000]}\n```\n\nIdentify ALL security vulnerabilities with severity (CRITICAL/HIGH/MEDIUM/LOW)."
            }],
            system_prompt="You are a security expert. Be thorough and specific about vulnerabilities.",
            model="reasoning",
            max_tokens=2000
        )
        
        if security_response.success:
            results['reviews'].append({
                'type': 'security',
                'content': security_response.content
            })
        
        # API Call 2: Bug Detection
        bug_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Find potential bugs in this {language} code:\n```{language}\n{code[:4000]}\n```\n\nList all potential bugs with line numbers."
            }],
            system_prompt="You are a bug hunter. Find subtle and obvious bugs.",
            model="reasoning"
        )
        
        if bug_response.success:
            results['reviews'].append({
                'type': 'bugs',
                'content': bug_response.content
            })
        
        # API Call 3: Performance Review
        perf_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Analyze performance issues in this {language} code:\n```{language}\n{code[:3500]}\n```\n\nIdentify bottlenecks and optimization opportunities."
            }],
            system_prompt="You are a performance optimization expert.",
            model="reasoning"
        )
        
        if perf_response.success:
            results['reviews'].append({
                'type': 'performance',
                'content': perf_response.content
            })
        
        # API Call 4: Code Style Review
        style_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Review code style and best practices for this {language} code:\n```{language}\n{code[:3000]}\n```\n\nSuggest improvements for readability and maintainability."
            }],
            system_prompt="You are a code quality expert. Focus on best practices.",
            model="reasoning"
        )
        
        if style_response.success:
            results['reviews'].append({
                'type': 'style',
                'content': style_response.content
            })
        
        return results
