from sqlalchemy import create_engine
from backend.core.configuration import config

class DatabaseEngine:
    def __init__(self):
        self._engine=create_engine(
            f"mysql+pymysql://{config.database_username}:{config.database_password}@localhost/{config.database_name}",
            echo=False
        )

    def check_engine(self):
        try:
            with self._engine.connect() as conn:
                return {
                    "status":"success",
                    "message":"Database Connection Sucessfull"
                }

        except Exception as e:
            return {
                    "status":"failure",
                    "message":'Database Connection Failure',
                    "reason":str(e)
                }
        
    def get_engine(self):
        return self._engine

if __name__=="__main__":
    db=DatabaseEngine()
    print(db.check_engine())