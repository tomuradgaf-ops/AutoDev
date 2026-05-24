"""
AutoDev - Autonomous Multi-Agent Coding System
Powered by Xiaomi MiMo API

A high-API-consumption project that uses multiple AI agents to analyze,
review, test, and document entire codebases automatically.
"""

import os
import sys
import json
import time
import asyncio
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from core.orchestrator import AgentOrchestrator
from core.api_client import MiMoAPIClient
from utils.stats import APIStats
from utils.report import ReportGenerator


def parse_args():
    parser = argparse.ArgumentParser(description="AutoDev - Multi-Agent Coding System")
    parser.add_argument("--repo", required=True, help="Path to repository to analyze")
    parser.add_argument("--agents", default="all", help="Agents to run (all|analyzer|reviewer|tester|docwriter|refactor)")
    parser.add_argument("--report", action="store_true", help="Generate full report")
    parser.add_argument("--output", default="./output", help="Output directory")
    parser.add_argument("--max-files", type=int, default=1000, help="Max files to process")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    return parser.parse_args()


async def main():
    args = parse_args()
    
    print("=" * 60)
    print("🤖 AutoDev - Autonomous Multi-Agent Coding System")
    print("   Powered by Xiaomi MiMo V2.5 API")
    print("=" * 60)
    print()
    
    # Initialize API stats tracker
    stats = APIStats()
    
    # Initialize MiMo client
    api_key = os.getenv("MIMO_API_KEY", "")
    if not api_key:
        print("⚠️  MIMO_API_KEY not set, using demo mode")
        api_key = "demo"
    
    client = MiMoAPIClient(api_key=api_key, stats=stats)
    
    # Initialize orchestrator
    orchestrator = AgentOrchestrator(
        client=client,
        repo_path=args.repo,
        agents=args.agents,
        max_files=args.max_files,
        stats=stats
    )
    
    print(f"📂 Repository: {args.repo}")
    print(f"🤖 Agents: {args.agents}")
    print(f"📊 Max files: {args.max_files}")
    print()
    
    # Scan repository
    print("🔍 Scanning repository...")
    repo_stats = await orchestrator.scan_repository()
    print(f"   Found {repo_stats['total_files']} files")
    print(f"   Total lines: {repo_stats['total_lines']:,}")
    print(f"   Languages: {', '.join(repo_stats['languages'].keys())}")
    print()
    
    # Run agents
    print("🚀 Starting agents...")
    results = await orchestrator.run_all_agents()
    
    # Print summary
    print()
    print("=" * 60)
    print("📊 ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"   Files analyzed: {stats.files_processed}")
    print(f"   API calls made: {stats.api_calls:,}")
    print(f"   Tokens consumed: {stats.tokens_consumed:,}")
    print(f"   Issues found: {stats.issues_found}")
    print(f"   Tests generated: {stats.tests_generated}")
    print(f"   Docs generated: {stats.docs_generated}")
    print()
    
    # Generate report if requested
    if args.report:
        print("📝 Generating report...")
        report_gen = ReportGenerator(output_dir=args.output)
        report_path = await report_gen.generate(results, stats)
        print(f"   Report saved: {report_path}")
    
    # Save raw results
    results_path = Path(args.output) / "results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "repo": args.repo,
            "stats": stats.to_dict(),
            "results": results
        }, f, indent=2)
    
    print(f"   Results saved: {results_path}")
    print()
    print("✅ Done!")
    
    return stats


if __name__ == "__main__":
    stats = asyncio.run(main())
    
    # Exit with API call count for verification
    print(f"\n💡 Total API calls: {stats.api_calls:,}")
