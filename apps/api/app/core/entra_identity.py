from dataclasses import dataclass
import os

AGENT_IDENTITIES = {
    "planner":   os.getenv("ENTRA_PLANNER_ID", "agent-planner-001"),
    "research":  os.getenv("ENTRA_RESEARCH_ID", "agent-research-002"),
    "executor":  os.getenv("ENTRA_EXECUTOR_ID", "agent-executor-003"),
    "validator": os.getenv("ENTRA_VALIDATOR_ID", "agent-validator-004"),
    "presenter": os.getenv("ENTRA_PRESENTER_ID", "agent-presenter-005"),
}

TENANT_ID = os.getenv("AZURE_TENANT_ID", "unknown")
CLIENT_ID = os.getenv("AZURE_CLIENT_ID", "unknown")

@dataclass
class EntraAgentIdentity:
    agent_id: str
    agent_name: str
    tenant_id: str
    client_id: str
    issuer: str = "https://login.microsoftonline.com"

    def to_dict(self):
        return {
            "agentId": self.agent_id,
            "agentName": self.agent_name,
            "tenantId": self.tenant_id,
            "clientId": self.client_id,
            "issuer": self.issuer,
            "identityProvider": "Microsoft Entra ID",
            "governed": True,
        }

def get_agent_identity(agent_name: str) -> EntraAgentIdentity:
    clean_name = agent_name.lower().replace("agent", "")
    agent_id = AGENT_IDENTITIES.get(clean_name, f"agent-{clean_name}-000")
    return EntraAgentIdentity(
        agent_id=agent_id,
        agent_name=agent_name,
        tenant_id=TENANT_ID,
        client_id=CLIENT_ID,
    )
