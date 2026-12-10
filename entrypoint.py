
import json
import os
import subprocess
import tempfile

api_key = os.environ.get("EXA_API_KEY")

if not api_key:
    raise RuntimeError("EXA_API_KEY is missing in Railway")

with open("/app/mcp_config.json", "r") as f:
    config = json.load(f)

config["mcpServers"]["exa"].setdefault("env", {})["EXA_API_KEY"] = api_key

with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
    json.dump(config, f)
    config_path = f.name

try:
    subprocess.run(
        ["mcp2xiaozhi", "--config", config_path, "run", "--all"],
        check=True
    )
finally:
    os.unlink(config_path)
