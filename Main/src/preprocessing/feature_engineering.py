import os
import pandas as pd
import numpy as np
import logging
import configparser
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.feature_selection import mutual_info_classif
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
import time
import pickle

# ---------------------- 1️⃣ CONFIGURATION MANAGEMENT ----------------------
config = configparser.ConfigParser()
config.read("/Users/namanjoshi/Workplace/AI-Powered-Customer-Analytics-And-Retention-Platform/Main/config/database.ini")

DB_USER = config["postgres"]["user"]
DB_PASSWORD = config["postgres"]["password"]
DB_HOST = config["postgres"]["host"]
DB_PORT = config["postgres"]["port"]
DB_NAME = config["postgres"]["database"]

# Set up logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# ---------------------- 2️⃣ DATABASE CONNECTION ----------------------
def get_db_connection():
    """Creates and returns a PostgreSQL database connection."""
    try:
        engine = create_engine(f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}')
        logging.info("✅ Successfully connected to the database.")
        return engine
    except SQLAlchemyError as e:
        logging.error(f"❌ Database connection failed: {e}")
        return None

# ---------------------- 3️⃣ DATA LOADING ----------------------
def load_data_from_db(engine):
    """Loads cleaned data from PostgreSQL."""
    try:
        df = pd.read_sql("SELECT * FROM customers", engine)
        logging.info(f"✅ Data successfully loaded. Shape: {df.shape}")
        return df
    except SQLAlchemyError as e:
        logging.error(f"❌ Failed to load data: {e}")
        return None

# ---------------------- 4️⃣ FEATURE ENGINEERING ----------------------
def feature_engineering(df):
    """Applies feature engineering and encoding to the dataset."""
    
    logging.info("🔹 Performing Feature Engineering...")
    
    # Convert total charges to numeric
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors='coerce').fillna(0)

    # Create a new engagement score feature
    engagement_cols = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]
    df[engagement_cols] = df[engagement_cols].replace({"Yes": 1, "No": 0, "No internet service": 0})
    df["EngagementScore"] = df[engagement_cols].sum(axis=1)

    # Map contract length
    df["ContractLength"] = df["Contract"].map({"Month-to-month": 1, "One year": 12, "Two year": 24}).fillna(0)

    # Identify if the payment is automatic
    df["PaymentSecurity"] = df["PaymentMethod"].str.contains("automatic", case=False, na=False).astype(int)

    # Label encoding for categorical features
    label_encoded_df = df.copy()
    label_encoders = {}
    categorical_columns = ["gender", "Partner", "Dependents", "PhoneService", "MultipleLines", "InternetService",
                           "OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", 
                           "StreamingMovies", "Contract", "PaperlessBilling", "PaymentMethod", "Churn"]

    for col in categorical_columns:
        label_encoders[col] = LabelEncoder()
        label_encoded_df[col] = label_encoders[col].fit_transform(df[col].astype(str))

    logging.info("✅ Feature Engineering Complete!")
    return label_encoded_df, label_encoders

# ---------------------- 5️⃣ FEATURE SELECTION ----------------------
def select_best_features(df):
    """Selects the top features based on mutual information."""
    logging.info("🔹 Selecting Best Features...")

    df = df.drop(columns=["customerID"], errors="ignore")  # Drop non-numeric ID column if exists
    
    X = df.drop(columns=["Churn"])
    y = df["Churn"]

    # Compute mutual information
    mutual_info = mutual_info_classif(X, y)
    selected_features = X.columns[np.argsort(mutual_info)[-10:]]  # Select top 10 features

    # Standardize selected features
    scaler = StandardScaler()
    X_selected = pd.DataFrame(scaler.fit_transform(X[selected_features]), columns=selected_features)
    
    logging.info("✅ Feature Selection Complete. Selected features: " + ", ".join(selected_features))
    return X_selected, y, scaler

# ---------------------- 6️⃣ MAIN FUNCTION TO EXECUTE PIPELINE ----------------------
def run_pipeline():
    """Runs the entire ETL and feature engineering pipeline."""
    
    start_time = time.time()  # Start tracking the overall time
    
    # Step 1: Get database connection
    engine = get_db_connection()
    if not engine:
        logging.error("❌ Stopping process due to database connection failure.")
        return
    
    # Step 2: Load data from DB
    load_start = time.time()
    df = load_data_from_db(engine)
    load_end = time.time()
    
    if df is None:
        logging.error("❌ Stopping process due to data loading failure.")
        return
    
    # Step 3: Feature Engineering
    feature_start = time.time()
    df, encoders = feature_engineering(df)
    feature_end = time.time()

    # Step 4: Feature Selection
    X, y, scaler = select_best_features(df)
    
    # Step 5: Save the final processed data
    processed_data_path = "data/processed_data.csv"
    os.makedirs("data", exist_ok=True)  # Ensure directory exists
    final_df = pd.DataFrame(X)
    final_df["Churn"] = y
    final_df.to_csv(processed_data_path, index=False)

    # Step 6: Save the scaler for later use in predictions
    scaler_path = "models/scaler.pkl"
    os.makedirs("models", exist_ok=True)  # Ensure directory exists
    with open(scaler_path, "wb") as scaler_file:
        pickle.dump(scaler, scaler_file)

    pipeline_end = time.time()
    
    # Logging performance metrics
    logging.info(f"✅ Pipeline Complete. Data saved at: {processed_data_path}")
    logging.info(f"✅ Scaler saved at: {scaler_path}")
    logging.info(f"Pipeline Steps Duration: Data Load: {load_end - load_start:.2f}s, Feature Engineering: {feature_end - feature_start:.2f}s, Total: {pipeline_end - start_time:.2f}s")

if __name__ == "__main__":
    run_pipeline()
