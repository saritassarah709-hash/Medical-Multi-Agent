import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("clinical-guidelines")


@mcp.tool()
def get_clinical_guidelines(case_type: str = "general") -> dict:
    """Retourne des règles générales d'orientation clinique académique."""
    data_path = Path(__file__).parent / "data" / "clinical_rules.json"
    rules = json.loads(data_path.read_text(encoding="utf-8"))
    return rules.get(case_type, rules["general"])


if __name__ == "__main__":
    mcp.run(transport="stdio")
