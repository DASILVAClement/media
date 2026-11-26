"""Point d'entrée : `python main.py` lance l'API (et sert l'app compilée si elle existe)."""
import os

import uvicorn
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host=os.environ.get("MEDIA_HOTE", "127.0.0.1"),
        port=int(os.environ.get("MEDIA_PORT", "8030")),
        reload=os.environ.get("MEDIA_RELOAD") == "1",
    )
