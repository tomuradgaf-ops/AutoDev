# 🤖 AutoDev - Autonomous Multi-Agent Coding System

**Powered by Xiaomi MiMo API**

AutoDev is an autonomous coding assistant that uses multiple AI agents to analyze, review, test, and document entire codebases. Each agent specializes in a specific task and makes extensive API calls to process code at scale.

## 🎯 Key Features

### Multi-Agent Architecture
- **CodeAnalyzer Agent** - Deep code structure analysis
- **CodeReviewer Agent** - Security & quality review  
- **TestGenerator Agent** - Auto-generate unit tests
- **DocWriter Agent** - Generate comprehensive documentation
- **RefactorAgent** - Suggest and apply code improvements

### Heavy API Consumption
- Each file analyzed = 3-5 API calls
- Full repo analysis = 100s-1000s of calls
- Iterative fixing loop = continuous API usage

## 📊 API Consumption Stats

| Task | Avg API Calls |
|------|---------------|
| Single file analysis | 5 calls |
| Full repo scan (100 files) | 500+ calls |
| Test generation per module | 50+ calls |
| Documentation generation | 100+ calls |
| **Total per full run** | **1000+ calls** |

## 🚀 Usage

```bash
# Analyze a repository
python3 main.py --repo /path/to/repo --agents all

# Run specific agent
python3 main.py --repo /path/to/repo --agent reviewer

# Generate full report
python3 main.py --repo /path/to/repo --report
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    AutoDev Orchestrator                  │
├─────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │ Analyzer │ │ Reviewer │ │   Test   │ │   Doc    │   │
│  │  Agent   │ │  Agent   │ │ Generator│ │  Writer  │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘   │
│       │            │            │            │          │
│       └────────────┴────────────┴────────────┘          │
│                         │                               │
│                    ┌────▼────┐                          │
│                    │  MiMo   │                          │
│                    │   API   │                          │
│                    └─────────┘                          │
└─────────────────────────────────────────────────────────┘
```

## 📝 Project Info

- **Author:** tomuradgaf-ops
- **API Backend:** Xiaomi MiMo V2.5
- **Total Tokens Target:** 1.6B (Max Plan)
- **Use Case:** Large-scale code analysis & automation
