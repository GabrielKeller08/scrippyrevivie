"""Configuration settings for ReviveAmbiental API"""

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings"""
    
    # API
    API_TITLE: str = "ReviveAmbiental"
    API_VERSION: str = "0.1.0"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Database/Data paths
    DATA_PATH: str = "data/nbr_tables"
    
    # NBR Tables
    NBR_LISTA_BRASILEIRA: str = "lista_brasileira.json"
    NBR_POPS_LIST: str = "pops_list.json"
    NBR_HAZARD_PROPERTIES: str = "hazard_properties.json"
    NBR_TOXICITY_LIMITS: str = "toxicity_limits.json"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
