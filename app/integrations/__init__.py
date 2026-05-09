"""
External integrations package.
"""
from app.integrations.makalu_client import MakaluClient
from app.integrations.samsara_client import SamsaraClient

__all__ = ["MakaluClient", "SamsaraClient"]
