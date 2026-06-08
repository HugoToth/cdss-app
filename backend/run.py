"""
Entry point pentru serverul Flask CDSS.
"""
from dotenv import load_dotenv
load_dotenv()

from app import create_app
from app.models.db import db

app = create_app()

if __name__ == "__main__":

    app.run(host="0.0.0.0", port=5000, debug=True)
