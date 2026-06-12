from flask import Flask
import boto3
import json
import os

app = Flask(__name__)

def get_secret():
    client = boto3.client("secretsmanager", region_name="us-east-1")
    secret = client.get_secret_value(SecretId="eb-project/app-secret")
    return json.loads(secret["SecretString"])

@app.route("/")
def home():
    secret_data = get_secret()
    app_name = secret_data.get("APP_NAME", "Unknown App")
    return f"App is running. VERSION 2 deployed with Blue-Green. Loaded from Secrets Manager: {app_name}"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)