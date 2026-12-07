import os
import logging
from app import app

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Import routes
import routes

# Import template filters
import filters

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
