"""
配置管理模块
管理邮件代理系统的所有配置参数
"""
import os
from typing import Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

import os
from dotenv import load_dotenv

load_dotenv()


llm_config={
            "temperature": 0,
            "config_list": [
                {
                    "model": os.getenv("AZURE_DEPLOYMENT_NAME"),  # This should match your deployment name
                    "api_key": os.getenv("AZURE_OPENAI_API_KEY"),
                    "base_url": os.getenv("AZURE_OPENAI_ENDPOINT"),
                    "api_type": "azure",
                    "api_version": os.getenv("AZURE_API_VERSION")
                }
                ]
        }

class EmailConfig(BaseSettings):
    """邮件配置"""
    # IMAP配置
    imap_server: str = Field(default="imap.gmail.com", env="IMAP_SERVER")
    imap_port: int = Field(default=993, env="IMAP_PORT")
    email_address: str = Field(default="", env="EMAIL_ADDRESS")
    email_password: str = Field(default="", env="EMAIL_PASSWORD")
    
    # SMTP配置
    smtp_server: str = Field(default="smtp.gmail.com", env="SMTP_SERVER")
    smtp_port: int = Field(default=587, env="SMTP_PORT")


class AIConfig(BaseSettings):
    """AI模型配置"""
    openai_api_key: str = Field(default="", env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    openai_base_url: str = Field(default="https://api.openai.com/v1", env="OPENAI_BASE_URL")
    model_provider: str = Field(default="openai", env="MODEL_PROVIDER")
    embedding_model: str = Field(default="text-embedding-ada-002", env="EMBEDDING_MODEL")
    temperature: float = Field(default=0.7, env="TEMPERATURE")
    max_tokens: int = Field(default=2000, env="MAX_TOKENS")


class DatabaseConfig(BaseSettings):
    """数据库配置"""
    sqlite_db_path: str = Field(default="./data/email_agent.db", env="SQLITE_DB_PATH")
    faiss_index_path: str = Field(default="./data/faiss_index", env="FAISS_INDEX_PATH")
    llama_index_path: str = Field(default="./data/llama_index", env="LLAMA_INDEX_PATH")


class SystemConfig(BaseSettings):
    """系统配置"""
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    confidence_threshold: float = Field(default=0.8, env="CONFIDENCE_THRESHOLD")
    max_history_emails: int = Field(default=100, env="MAX_HISTORY_EMAILS")
    rag_top_k: int = Field(default=5, env="RAG_TOP_K")
    data_dir: str = Field(default="./data", env="DATA_DIR")


class Config:
    """主配置类"""
    def __init__(self):
        self.email = EmailConfig()
        self.ai = AIConfig()
        self.database = DatabaseConfig()
        self.system = SystemConfig()
        
        # 确保数据目录存在
        os.makedirs(os.path.dirname(self.database.sqlite_db_path), exist_ok=True)
        os.makedirs(self.database.faiss_index_path, exist_ok=True)
        os.makedirs(self.database.llama_index_path, exist_ok=True)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "email": self.email.dict(),
            "ai": self.ai.dict(),
            "database": self.database.dict(),
            "system": self.system.dict()
        }


# 全局配置实例
config = Config()