"""
Test Generator Agent - Auto-generate unit tests
Makes 5-8 API calls per file
"""

from typing import Dict


class TestGeneratorAgent:
    """
    Generates comprehensive unit tests for code
    Each file = 5-8 API calls (very high token consumption)
    """
    
    name = "TestGenerator"
    
    def __init__(self, client):
        self.client = client
    
    async def process(self, code: str, language: str, filename: str) -> Dict:
        """Generate tests for a file - makes multiple API calls"""
        
        results = {
            'filename': filename,
            'language': language,
            'tests_generated': 0,
            'test_code': [],
            'coverage_estimates': {}
        }
        
        # Determine test framework
        frameworks = {
            'python': 'pytest',
            'javascript': 'jest',
            'typescript': 'jest',
            'java': 'junit',
            'go': 'testing',
            'rust': 'cargo test',
        }
        framework = frameworks.get(language, 'pytest')
        
        # API Call 1: Analyze testable components
        analyze_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Identify all testable functions/methods in this {language} code:\n```{language}\n{code[:4000]}\n```\n\nList each function with its inputs/outputs."
            }],
            system_prompt="You are a test planning expert. Identify all testable units.",
            model="reasoning"
        )
        
        # API Call 2: Generate unit tests
        unittest_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Generate comprehensive unit tests using {framework} for this {language} code:\n```{language}\n{code[:4000]}\n```\n\nInclude happy paths, edge cases, and error handling."
            }],
            system_prompt=f"You are a test engineer. Generate production-ready {framework} tests.",
            model="reasoning",
            max_tokens=3000
        )
        
        if unittest_response.success:
            results['test_code'].append({
                'type': 'unit_tests',
                'framework': framework,
                'code': unittest_response.content
            })
            results['tests_generated'] += 10  # Estimate
        
        # API Call 3: Generate integration tests
        integration_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Generate integration tests for this {language} code:\n```{language}\n{code[:3000]}\n```\n\nFocus on component interactions."
            }],
            system_prompt=f"You are an integration testing expert for {language}.",
            model="reasoning"
        )
        
        if integration_response.success:
            results['test_code'].append({
                'type': 'integration_tests',
                'code': integration_response.content
            })
            results['tests_generated'] += 5
        
        # API Call 4: Generate edge case tests
        edge_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Generate edge case tests for this {language} code:\n```{language}\n{code[:3000]}\n```\n\nFocus on boundary conditions, null inputs, and error cases."
            }],
            system_prompt="You specialize in finding and testing edge cases.",
            model="reasoning"
        )
        
        if edge_response.success:
            results['test_code'].append({
                'type': 'edge_case_tests',
                'code': edge_response.content
            })
            results['tests_generated'] += 8
        
        # API Call 5: Generate mock data
        mock_response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"Generate mock data and fixtures for testing this {language} code:\n```{language}\n{code[:2500]}\n```"
            }],
            system_prompt="You are a test fixture generation expert.",
            model="reasoning"
        )
        
        if mock_response.success:
            results['test_code'].append({
                'type': 'mocks_fixtures',
                'code': mock_response.content
            })
        
        return results
