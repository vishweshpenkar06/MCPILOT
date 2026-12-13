# Tool schema sources (v2)

Real MCP server tool schemas below were transcribed and adapted to this
repo's `Tool` format (name/description/inputSchema) from the cited upstream
source files (fetched 2026-12-12). Field names, required fields, types, and
defaults match the upstream tool definitions; descriptions are shortened.
The remaining tools in this repo (48 seen + 10 unseen `*_test` corpus) are
synthetic schemas authored in `scripts/make_tools.py`.

| Tool | Upstream source |
|---|---|
| `convert_time` | https://github.com/modelcontextprotocol/servers/blob/main/src/time/src/mcp_server_time/server.py |
| `fetch` | https://github.com/modelcontextprotocol/servers/blob/main/src/fetch/src/mcp_server_fetch/server.py |
| `get_current_time` | https://github.com/modelcontextprotocol/servers/blob/main/src/time/src/mcp_server_time/server.py |
| `get_file_info` | https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts |
| `git_create_branch` | https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py |
| `git_diff_unstaged` | https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py |
| `git_log` | https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py |
| `git_show` | https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py |
| `git_status` | https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py |
| `list_directory` | https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts |
| `read_file` | https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts |
| `search_files` | https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts |
| `search_nodes` | https://github.com/modelcontextprotocol/servers/blob/main/src/memory/index.ts |
| `write_file` | https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts |
