import sys
import os
from src.etl.etl_pipeline import run_pipeline  # Import run_pipeline from the correct location

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

if __name__ == "__main__":
    # Run the preprocessing step (if needed)
    run_pipeline()

    # Start the Flask app programmatically if necessary
    from src.api.predict_api import app  # Import Flask app from predict_api
    app.run(debug=True, port=5000)
