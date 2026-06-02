"""Client MCP minimal.

Le client lance le serveur MCP local en transport stdio et appelle l'outil
get_clinical_guidelines. Si le serveur MCP n'est pas disponible pendant une
présentation, un fallback local est utilisé pour ne pas bloquer la démo.
"""

import asyncio
import json
from pathlib import Path
from typing import Any


FALLBACK_GUIDELINES = {
    "general": {
        "orientation": "Surveillance prudente, repos et hydratation.",
        "advice": [
            "Se reposer et éviter les efforts importants.",
            "Boire suffisamment d'eau.",
            "Surveiller l'évolution des symptômes.",
            "Consulter un professionnel de santé en cas d'aggravation.",
        ],
    },
    "respiratory": {
        "orientation": "Surveillance respiratoire prudente.",
        "advice": [
            "Se reposer.",
            "S'hydrater régulièrement.",
            "Surveiller la fièvre, la toux et la gêne respiratoire.",
            "Consulter rapidement si les symptômes s'aggravent.",
        ],
    },
    "red_flags": {
        "orientation": "Présence possible de signaux d'alerte : avis médical rapide recommandé.",
        "advice": [
            "Ne pas attendre si les symptômes sont sévères ou progressent rapidement.",
            "Contacter rapidement un médecin ou un service adapté.",
            "Éviter l'automédication non encadrée.",
        ],
    },
}


def _extract_text_from_mcp_result(result: Any) -> str:
    """Convertit une réponse MCP en texte exploitable."""
    try:
        content = getattr(result, "content", [])
        if content:
            first = content[0]
            text = getattr(first, "text", None)
            if text:
                return text
    except Exception:
        pass
    return str(result)


async def _call_mcp_tool(case_type: str) -> str:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    project_root = Path(__file__).resolve().parents[3]
    server_path = project_root / "mcp_server" / "server.py"

    server_params = StdioServerParameters(
        command="python",
        args=[str(server_path)],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(
                "get_clinical_guidelines",
                {"case_type": case_type},
            )
            return _extract_text_from_mcp_result(result)


def get_clinical_guidelines(case_type: str = "general") -> str:
    """Retourne des recommandations générales depuis MCP, avec fallback local."""
    case_type = case_type or "general"

    try:
        return asyncio.run(_call_mcp_tool(case_type))
    except RuntimeError:
        # Cas où un event loop existe déjà : fallback simple pour la démo.
        pass
    except Exception:
        # Le projet reste démontrable même si MCP n'est pas lancé correctement.
        pass

    data = FALLBACK_GUIDELINES.get(case_type, FALLBACK_GUIDELINES["general"])
    return json.dumps(data, ensure_ascii=False, indent=2)
