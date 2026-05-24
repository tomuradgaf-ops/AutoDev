"""
MiMo API Client - Handles all API communication with Xiaomi MiMo
Optimized for high-volume token consumption
"""

import asyncio
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

import httpx


@dataclass
class APIResponse:
    """API response wrapper"""
    content: str
    tokens_used: int
    model: str
    latency_ms: int
    success: bool
    error: Optional[str] = None


class MiMoAPIClient:
    """
    MiMo API Client - High-performance async client for MiMo models
    
    Supports:
    - MiMo-V2.5-0301 (Flagship reasoning model)
    - MiMo-VL-0301 (Multimodal)
    - MiMo-TTS-0201 (Text-to-speech)
    """
    
    BASE_URL = "https://api.xiaomimimo.com/v1"
    
    MODELS = {
        "reasoning": "MiMo-V2.5-0301",
        "multimodal": "MiMo-VL-0301", 
        "tts": "MiMo-TTS-0201",
        "fast": "MiMo-V2.5-0301",  # Use same for now
    }
    
    def __init__(self, api_key: str, stats=None, max_concurrent: int = 10):
        self.api_key = api_key
        self.stats = stats
        self.max_concurrent = max_concurrent
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._client = None
        
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=60.0,
                limits=httpx.Limits(
                    max_connections=self.max_concurrent * 2,
                    max_keepalive_connections=self.max_concurrent
                )
            )
        return self._client
    
    async def close(self):
        """Close HTTP client"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "reasoning",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system_prompt: Optional[str] = None
    ) -> APIResponse:
        """
        Send chat completion request to MiMo API
        
        This is the main method that consumes tokens.
        Each call can consume hundreds to thousands of tokens.
        """
        async with self._semaphore:
            client = await self._get_client()
            
            # Prepare messages
            full_messages = []
            if system_prompt:
                full_messages.append({"role": "system", "content": system_prompt})
            full_messages.extend(messages)
            
            payload = {
                "model": self.MODELS.get(model, model),
                "messages": full_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": False
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            start_time = time.time()
            
            try:
                response = await client.post(
                    f"{self.BASE_URL}/chat/completions",
                    json=payload,
                    headers=headers
                )
                
                latency_ms = int((time.time() - start_time) * 1000)
                
                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    tokens = data.get("usage", {}).get("total_tokens", 0)
                    
                    # Track stats
                    if self.stats:
                        self.stats.record_api_call(tokens, latency_ms)
                    
                    return APIResponse(
                        content=content,
                        tokens_used=tokens,
                        model=payload["model"],
                        latency_ms=latency_ms,
                        success=True
                    )
                else:
                    return APIResponse(
                        content="",
                        tokens_used=0,
                        model=payload["model"],
                        latency_ms=latency_ms,
                        success=False,
                        error=f"HTTP {response.status_code}: {response.text[:200]}"
                    )
                    
            except Exception as e:
                latency_ms = int((time.time() - start_time) * 1000)
                return APIResponse(
                    content="",
                    tokens_used=0,
                    model=self.MODELS.get(model, model),
                    latency_ms=latency_ms,
                    success=False,
                    error=str(e)
                )
    
    async def batch_completion(
        self,
        messages_list: List[List[Dict[str, str]]],
        model: str = "reasoning",
        **kwargs
    ) -> List[APIResponse]:
        """
        Process multiple completions concurrently
        This method maximizes API consumption for high-tier qualification
        """
        tasks = [
            self.chat_completion(messages, model=model, **kwargs)
            for messages in messages_list
        ]
        return await asyncio.gather(*tasks)
    
    async def analyze_code(
        self,
        code: str,
        language: str,
        analysis_type: str = "full"
    ) -> APIResponse:
        """
        Analyze code snippet - consumes 500-2000 tokens per call
        """
        system_prompt = f"""You are an expert code analyzer for {language}.
Analyze the following code thoroughly for:
1. Code quality and structure
2. Potential bugs and issues
3. Security vulnerabilities
4. Performance optimizations
5. Best practices compliance

Provide detailed analysis with specific line references."""

        user_prompt = f"""Analyze this {language} code:

```{language}
{code}
```

Provide your analysis in structured format."""

        return await self.chat_completion(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=system_prompt,
            model="reasoning",
            max_tokens=2048
        )
    
    async def generate_tests(
        self,
        code: str,
        language: str,
        test_framework: str = "pytest"
    ) -> APIResponse:
        """
        Generate unit tests - consumes 1000-3000 tokens per call
        """
        system_prompt = f"""You are an expert test engineer.
Generate comprehensive unit tests using {test_framework} for {language}.
Include:
1. Happy path tests
2. Edge cases
3. Error handling tests
4. Mock usage where appropriate
5. Test fixtures and helpers"""

        user_prompt = f"""Generate complete unit tests for this code:

```{language}
{code}
```

Return ONLY the test code, no explanations."""

        return await self.chat_completion(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=system_prompt,
            model="reasoning",
            max_tokens=3000
        )
    
    async def generate_docs(
        self,
        code: str,
        language: str,
        doc_format: str = "markdown"
    ) -> APIResponse:
        """
        Generate documentation - consumes 500-2000 tokens per call
        """
        system_prompt = f"""You are a technical writer specializing in {language}.
Generate comprehensive documentation in {doc_format} format.
Include:
1. Overview and purpose
2. API documentation
3. Usage examples
4. Parameters and return values
5. Error handling"""

        user_prompt = f"""Generate documentation for this code:

```{language}
{code}
```

Be thorough and include code examples."""

        return await self.chat_completion(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=system_prompt,
            model="reasoning",
            max_tokens=2048
        )
    
    async def suggest_refactoring(
        self,
        code: str,
        language: str
    ) -> APIResponse:
        """
        Suggest code refactoring - consumes 800-2500 tokens per call
        """
        system_prompt = f"""You are a senior {language} developer.
Analyze the code and suggest specific refactoring improvements.
Focus on:
1. Code duplication removal
2. Design pattern application
3. SOLID principles
4. Readability improvements
5. Performance optimizations

Provide the refactored code."""

        user_prompt = f"""Refactor this code for better quality:

```{language}
{code}
```"""

        return await self.chat_completion(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=system_prompt,
            model="reasoning",
            max_tokens=3000
        )
