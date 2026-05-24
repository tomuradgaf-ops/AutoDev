"""
Agent Orchestrator - Manages multiple AI agents and coordinates their work
This is where the heavy API consumption happens through parallel agent execution
"""

import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from .api_client import MiMoAPIClient
from agents.analyzer import CodeAnalyzerAgent
from agents.reviewer import CodeReviewerAgent
from agents.tester import TestGeneratorAgent
from agents.docwriter import DocWriterAgent
from agents.refactor import RefactorAgent


class AgentOrchestrator:
    """
    Orchestrates multiple AI agents to analyze codebases
    
    Each agent makes multiple API calls:
    - Analyzer: 3-5 calls per file
    - Reviewer: 4-6 calls per file
    - Tester: 5-8 calls per file
    - DocWriter: 3-4 calls per file
    - Refactor: 4-6 calls per file
    
    Total: 19-29 API calls per file
    For 100 files = 1900-2900 API calls!
    """
    
    SUPPORTED_EXTENSIONS = {
        '.py': 'python',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.java': 'java',
        '.go': 'go',
        '.rs': 'rust',
        '.cpp': 'cpp',
        '.c': 'c',
        '.rb': 'ruby',
        '.php': 'php',
    }
    
    def __init__(
        self,
        client: MiMoAPIClient,
        repo_path: str,
        agents: str = "all",
        max_files: int = 1000,
        stats = None
    ):
        self.client = client
        self.repo_path = Path(repo_path)
        self.max_files = max_files
        self.stats = stats
        
        # Initialize agents
        self.agents = self._init_agents(agents)
        
        # Storage
        self.files: List[Dict] = []
        self.results: Dict[str, Any] = {}
        
    def _init_agents(self, agents_config: str) -> Dict:
        """Initialize requested agents"""
        all_agents = {
            'analyzer': CodeAnalyzerAgent(self.client),
            'reviewer': CodeReviewerAgent(self.client),
            'tester': TestGeneratorAgent(self.client),
            'docwriter': DocWriterAgent(self.client),
            'refactor': RefactorAgent(self.client),
        }
        
        if agents_config == 'all':
            return all_agents
        else:
            requested = [a.strip() for a in agents_config.split(',')]
            return {k: v for k, v in all_agents.items() if k in requested}
    
    async def scan_repository(self) -> Dict:
        """
        Scan repository to find all code files
        This makes initial API calls to understand the codebase structure
        """
        print("   Scanning for code files...")
        
        files = []
        for ext, language in self.SUPPORTED_EXTENSIONS.items():
            for file_path in self.repo_path.rglob(f"*{ext}"):
                # Skip hidden files and common ignore patterns
                if any(part.startswith('.') for part in file_path.parts):
                    continue
                if any(ignore in str(file_path) for ignore in ['node_modules', 'venv', '__pycache__', 'vendor']):
                    continue
                    
                try:
                    content = file_path.read_text(encoding='utf-8', errors='ignore')
                    lines = len(content.splitlines())
                    
                    files.append({
                        'path': str(file_path.relative_to(self.repo_path)),
                        'language': language,
                        'extension': ext,
                        'lines': lines,
                        'content': content[:10000],  # First 10k chars for preview
                    })
                except Exception as e:
                    print(f"   ⚠️ Error reading {file_path}: {e}")
        
        # Sort by lines (process larger files first for max API consumption)
        files.sort(key=lambda x: x['lines'], reverse=True)
        self.files = files[:self.max_files]
        
        # Calculate stats
        total_lines = sum(f['lines'] for f in self.files)
        languages = {}
        for f in self.files:
            lang = f['language']
            languages[lang] = languages.get(lang, 0) + 1
        
        stats = {
            'total_files': len(self.files),
            'total_lines': total_lines,
            'languages': languages,
            'files': self.files
        }
        
        # Make initial API call to understand codebase
        if self.files:
            await self._analyze_codebase_overview()
        
        return stats
    
    async def _analyze_codebase_overview(self):
        """Make API call to get codebase overview - consumes tokens"""
        # Sample some files for overview
        sample_files = self.files[:5]
        sample_summary = "\n".join([
            f"- {f['path']} ({f['language']}, {f['lines']} lines)"
            for f in sample_files
        ])
        
        response = await self.client.chat_completion(
            messages=[{
                "role": "user",
                "content": f"""Analyze this codebase sample and provide architectural insights:

Files found:
{sample_summary}

What is the overall architecture and main purpose of this codebase?"""
            }],
            system_prompt="You are a software architect. Provide detailed analysis.",
            model="reasoning"
        )
        
        if self.stats:
            self.stats.files_processed += 1
    
    async def run_all_agents(self) -> Dict:
        """
        Run all agents on all files
        This is where the massive API consumption happens!
        """
        results = {}
        
        # Process files in batches for parallel execution
        batch_size = 5
        
        for agent_name, agent in self.agents.items():
            print(f"   Running {agent_name} agent...")
            agent_results = []
            
            for i in range(0, len(self.files), batch_size):
                batch = self.files[i:i+batch_size]
                
                # Run agent on batch concurrently
                tasks = [
                    self._run_agent_on_file(agent, file_data)
                    for file_data in batch
                ]
                
                batch_results = await asyncio.gather(*tasks)
                agent_results.extend(batch_results)
                
                # Progress update
                processed = min(i + batch_size, len(self.files))
                print(f"      Processed {processed}/{len(self.files)} files")
            
            results[agent_name] = agent_results
        
        self.results = results
        return results
    
    async def _run_agent_on_file(self, agent, file_data: Dict) -> Dict:
        """Run a single agent on a single file"""
        try:
            result = await agent.process(
                code=file_data['content'],
                language=file_data['language'],
                filename=file_data['path']
            )
            
            if self.stats:
                self.stats.files_processed += 1
                if result.get('issues'):
                    self.stats.issues_found += len(result['issues'])
                if result.get('tests_generated'):
                    self.stats.tests_generated += result['tests_generated']
                if result.get('docs_generated'):
                    self.stats.docs_generated += result['docs_generated']
            
            return {
                'file': file_data['path'],
                'agent': agent.name,
                'success': True,
                'result': result
            }
            
        except Exception as e:
            return {
                'file': file_data['path'],
                'agent': agent.name,
                'success': False,
                'error': str(e)
            }
    
    async def get_summary(self) -> Dict:
        """Get summary of all agent results"""
        summary = {
            'total_files': len(self.files),
            'agents_run': list(self.agents.keys()),
            'total_api_calls': self.stats.api_calls if self.stats else 0,
            'total_tokens': self.stats.tokens_consumed if self.stats else 0,
        }
        
        for agent_name, results in self.results.items():
            summary[f'{agent_name}_processed'] = len([r for r in results if r['success']])
            summary[f'{agent_name}_failed'] = len([r for r in results if not r['success']])
        
        return summary
