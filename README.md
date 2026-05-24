# Pharma MCP Server

A [Model Context Protocol](https://modelcontextprotocol.io) server that exposes FDA pharmaceutical data to any MCP-compatible LLM client (Claude Desktop, Cursor, custom agents, etc.). Built with [FastMCP](https://gofastmcp.com).

## What it does

Two tools, both hitting the free [openFDA API](https://open.fda.gov/apis/):

- **`lookup_drug`** — Returns the official FDA-approved drug label for a brand-name drug (indications, warnings, dosage, contraindications).
- **`get_drug_adverse_events`** — Returns aggregated real-world adverse event reports from the FDA's FAERS database for a given drug.

The two tools answer different clinical questions. The label is what the manufacturer documented at approval. FAERS is what patients and providers have actually reported post-market. The LLM picks between them based on the user's question.

## Demo

When connected to Claude Desktop:

> **User:** What are the FDA warnings on the official label for Advil?
> **Claude:** *(calls `lookup_drug`)* Returns the NSAID stomach bleeding warning, heart attack/stroke warning, allergy alert, etc., direct from the label.

> **User:** What side effects have people actually reported to the FDA after taking Advil?
> **Claude:** *(calls `get_drug_adverse_events` multiple times to filter for reports where Advil is the suspect drug, not just a concomitant medication)* Returns a careful summary distinguishing signal from causation, with the right caveats about FAERS data.

The routing between the two tools is driven entirely by their docstrings. No manual orchestration.

## Setup

### Requirements
- Python 3.10 or higher
- An MCP-compatible client (e.g., Claude Desktop)

### Install

```bash
git clone https://github.com/YOUR_USERNAME/pharma-mcp-server.git
cd pharma-mcp-server
python -m venv venv
# Windows
.\venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate
python -m pip install -r requirements.txt
```

### Test the server in isolation

```bash
fastmcp dev inspector server.py:mcp
```

This launches MCP Inspector in your browser, where you can call the tools directly without a client.

### Connect to Claude Desktop

Add this to your `claude_desktop_config.json` (Windows: `%APPDATA%\Claude\claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "pharma-tools": {
      "command": "ABSOLUTE_PATH_TO/venv/Scripts/python.exe",
      "args": ["ABSOLUTE_PATH_TO/server.py"]
    }
  }
}
```

Replace `ABSOLUTE_PATH_TO` with the full path on your machine. On Windows, escape every backslash as `\\` in JSON.

Restart Claude Desktop. The `pharma-tools` server should show as `running` under Settings → Developer.

## How it works

Each tool is a Python function decorated with `@mcp.tool()`. FastMCP introspects the function's name, type hints, and docstring, and exposes them to MCP clients as a structured tool schema. When a connected LLM decides a tool is relevant to the user's query, it sends a `tools/call` request over STDIO. FastMCP routes that to the underlying Python function, runs it, and returns the result.

The docstrings are the LLM-facing tool descriptions. They are not Python comments — they are part of the prompt the model reads when choosing which tool to call.

## What I learned building this

- **MCP is a contract, not a framework.** The same server works with any MCP-compatible client. No client-specific code anywhere.
- **The transport is invisible but real.** STDIO means the client owns the server's lifecycle. The client spawns Python, attaches pipes to stdin/stdout, and kills the process when it shuts down. No ports, no network, until you switch to HTTP transport.
- **Docstrings are functional, not decorative.** Tool routing quality is directly proportional to docstring clarity.
- **Environment isolation is harder than it looks on Windows.** Multiple Python installs plus Anaconda plus a venv can cause `pip` and `python` to resolve to different interpreters. Always use `python -m pip install` instead of bare `pip install` to bind pip to the active Python.
- **Agentic behavior emerges from tools + loops.** When the model calls a tool, reads the result, and decides to call again with different parameters, that's the agent loop. Your tools are eyes. The model is the brain.

## Tech stack

- Python 3.10+
- FastMCP 3.x
- requests
- openFDA public API (no auth required)