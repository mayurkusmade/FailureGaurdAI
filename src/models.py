import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import pickle
import os

class MLPipeline:
    def __init__(self):
        self.scaler = StandardScaler()
        # Anomaly Model: IForest
        self.anomaly_model = IsolationForest(contamination=0.1, random_state=42)
        # Failure Prediction: Logistic Regression
        self.failure_model = LogisticRegression()
        self.is_trained = False

    def generate_synthetic_training_data(self, n_samples=1000):
        """Generates a synthetic dataset to train the initial models."""
        np.random.seed(42)
        
        # 70% Normal
        n_normal = int(n_samples * 0.7)
        normal_data = np.column_stack([
            np.random.normal(15, 5, n_normal),  # CPU
            np.random.normal(30, 5, n_normal),  # Mem
            np.random.normal(10, 5, n_normal),  # Disk
            np.random.normal(45, 3, n_normal)   # Temp
        ])
        labels_normal = np.zeros(n_normal)
        
        # 30% Critical/Failure
        n_fail = n_samples - n_normal
        fail_data = np.column_stack([
            np.random.normal(85, 10, n_fail),   # CPU
            np.random.normal(90, 5, n_fail),    # Mem
            np.random.normal(200, 50, n_fail),  # Disk
            np.random.normal(95, 10, n_fail)    # Temp
        ])
        labels_fail = np.ones(n_fail) # 1 = Failure
        
        X = np.vstack([normal_data, fail_data])
        y = np.hstack([labels_normal, labels_fail])
        
        # Shuffle
        indices = np.arange(X.shape[0])
        np.random.shuffle(indices)
        return X[indices], y[indices]

    def train(self, save_path="models"):
        print("Training models...")
        X, y = self.generate_synthetic_training_data()
        
        # Save training data for reproducibility
        data_path = "data"
        if not os.path.exists(data_path):
            os.makedirs(data_path)
        
        # Combine X and y for saving
        train_df = pd.DataFrame(X, columns=['cpu', 'mem', 'disk', 'temp'])
        train_df['target'] = y
        train_df.to_csv(os.path.join(data_path, "training_data.csv"), index=False)
        
        # 1. Fit Anomaly Model (Unsupervised)
        self.anomaly_model.fit(X)
        
        # 2. Fit Failure Predictor (Supervised)
        self.failure_model.fit(self.scaler.fit_transform(X), y)
        
        self.is_trained = True
        print("Training complete.")
        
        # Save models
        self.save_models(save_path)

    def save_models(self, path="models"):
        if not os.path.exists(path):
            os.makedirs(path)
            
        with open(os.path.join(path, "anomaly_model.pkl"), "wb") as f:
            pickle.dump(self.anomaly_model, f)
        with open(os.path.join(path, "failure_model.pkl"), "wb") as f:
            pickle.dump(self.failure_model, f)
        with open(os.path.join(path, "scaler.pkl"), "wb") as f:
            pickle.dump(self.scaler, f)
        print(f"Models saved to {path}")

    def load_models(self, path="models"):
        try:
            with open(os.path.join(path, "anomaly_model.pkl"), "rb") as f:
                self.anomaly_model = pickle.load(f)
            with open(os.path.join(path, "failure_model.pkl"), "rb") as f:
                self.failure_model = pickle.load(f)
            with open(os.path.join(path, "scaler.pkl"), "rb") as f:
                self.scaler = pickle.load(f)
            self.is_trained = True
            print(f"Models loaded from {path}")
            return True
        except FileNotFoundError:
            print("No saved models found.")
            return False

    def predict(self, feature_dict):
        """
        Input: dict {'cpu_usage': 10, 'memory_usage': ...}
        Output: (anomaly_score, failure_prob)
        """
        if not self.is_trained:
            # Try loading first
            if not self.load_models():
                self.train()

        features = np.array([[
            feature_dict['cpu_usage'],
            feature_dict['memory_usage'],
            feature_dict['disk_io'],
            feature_dict['temperature']
        ]])
        
        # Anomaly Score
        raw_anomaly = self.anomaly_model.decision_function(features)[0]
        anomaly_score = 1 - ((raw_anomaly + 0.5) / 1.0) 
        anomaly_score = np.clip(anomaly_score, 0, 1)

        # Failure Probability
        scaled_features = self.scaler.transform(features)
        fail_prob = self.failure_model.predict_proba(scaled_features)[0][1] 
        
        return anomaly_score, fail_prob

if __name__ == "__main__":
    ml = MLPipeline()
    ml.train()
    test_normal = {'cpu_usage': 15, 'memory_usage': 30, 'disk_io': 10, 'temperature': 45}
    test_crit = {'cpu_usage': 99, 'memory_usage': 95, 'disk_io': 300, 'temperature': 110}
    
    print(f"Normal: {ml.predict(test_normal)}")
    print(f"Critical: {ml.predict(test_crit)}")
