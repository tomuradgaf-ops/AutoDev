"""
API Statistics Tracker
Tracks API consumption metrics for proof of usage
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class APIStats:
    """
    Tracks API consumption statistics
    This data is used as proof for MiMo token plan application
    """
    
    # Counters
    api_calls: int = 0
    tokens_consumed: int = 0
    files_processed: int = 0
    issues_found: int = 0
    tests_generated: int = 0
    docs_generated: int = 0
    
    # Timing
    start_time: float = field(default_factory=time.time)
    end_time: float = 0
    
    # Per-model breakdown
    model_calls: Dict[str, int] = field(default_factory=dict)
    model_tokens: Dict[str, int] = field(default_factory=dict)
    
    # Latency tracking
    latencies: List[int] = field(default_factory=list)
    
    def record_api_call(self, tokens: int, latency_ms: int, model: str = "MiMo-V2.5-0301"):
        """Record a single API call"""
        self.api_calls += 1
        self.tokens_consumed += tokens
        self.latencies.append(latency_ms)
        
        # Track per-model
        self.model_calls[model] = self.model_calls.get(model, 0) + 1
        self.model_tokens[model] = self.model_tokens.get(model, 0) + tokens
    
    def get_summary(self) -> Dict:
        """Get summary statistics"""
        self.end_time = time.time()
        duration = self.end_time - self.start_time
        
        avg_latency = sum(self.latencies) / len(self.latencies) if self.latencies else 0
        
        return {
            "total_api_calls": self.api_calls,
            "total_tokens_consumed": self.tokens_consumed,
            "files_processed": self.files_processed,
            "issues_found": self.issues_found,
            "tests_generated": self.tests_generated,
            "docs_generated": self.docs_generated,
            "duration_seconds": round(duration, 2),
            "avg_latency_ms": round(avg_latency, 2),
            "calls_per_minute": round(self.api_calls / (duration / 60), 2) if duration > 0 else 0,
            "tokens_per_minute": round(self.tokens_consumed / (duration / 60), 2) if duration > 0 else 0,
            "model_breakdown": {
                "calls": self.model_calls,
                "tokens": self.model_tokens
            }
        }
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return self.get_summary()
    
    def print_summary(self):
        """Print formatted summary"""
        summary = self.get_summary()
        
        print("\n" + "=" * 50)
        print("📊 API CONSUMPTION STATISTICS")
        print("=" * 50)
        print(f"Total API Calls:      {summary['total_api_calls']:,}")
        print(f"Total Tokens:         {summary['total_tokens_consumed']:,}")
        print(f"Files Processed:      {summary['files_processed']:,}")
        print(f"Issues Found:         {summary['issues_found']:,}")
        print(f"Tests Generated:      {summary['tests_generated']:,}")
        print(f"Docs Generated:       {summary['docs_generated']:,}")
        print(f"Duration:             {summary['duration_seconds']:.2f}s")
        print(f"Avg Latency:          {summary['avg_latency_ms']:.2f}ms")
        print(f"Calls/Minute:         {summary['calls_per_minute']:.2f}")
        print(f"Tokens/Minute:        {summary['tokens_per_minute']:.2f}")
        print("=" * 50)
