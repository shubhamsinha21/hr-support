from dataclasses import dataclass

@dataclass(frozen=True)

# Defines an immutable user identity with tenant, group, and admin details.

class Principal:
    subject: str = "demo-operator"
    tenant: str = "demo-workspace"
    groups: tuple[str, ...] = ("workspace",)
    admin: bool = True

def principal() -> Principal:
    """
    Provides the default demo user principal.
    """
    return Principal()