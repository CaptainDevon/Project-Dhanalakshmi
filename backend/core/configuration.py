import os
from dotenv import load_dotenv
load_dotenv()


class Config:
    # Health check
    healthcheck: str = os.getenv("HEALTH_CHECk")


    # Database Credentials
    database_username:str = os.getenv("DATABASE_USERNAME")
    database_password:str = os.getenv("DATABASE_PASSWORD")
    database_name: str = os.getenv("DATABASE_NAME")

config: Config= Config()

if __name__=="__main__":
    print(config.healthcheck)