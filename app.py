from flask import Flask, jsonify, render_template, request, redirect, url_for
from pymongo import MongoClient
from dotenv import load_dotenv
import json
import os

# Load environment variables
load_dotenv()

# Create Flask application
app = Flask(__name__)

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

# Database and collection
db = client["FlaskDB"]
collection = db["students"]
todo_collection = db["todo_items"]


# TASK 1: JSON API Route
@app.route('/api')
def get_data():
    try:
        with open('data.json', 'r') as file:
            data = json.load(file)

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# TASK 2: Display Frontend Form
@app.route('/')
def home():
    return render_template('index.html')


# TASK 2: Submit Form Data
@app.route('/submit', methods=['POST'])
def submit():

    name = request.form.get('name')
    email = request.form.get('email')
    age = request.form.get('age')

    try:
        # Check MongoDB connection
        client.admin.command('ping')

        # Insert data into MongoDB
        student_data = {
            "name": name,
            "email": email,
            "age": int(age)
        }

        collection.insert_one(student_data)

        # Redirect to success page
        return render_template('success.html')

    except Exception as e:
        # Display error on the same form page
        return render_template(
            'index.html',
            error=str(e)
        )

# TASK 3: To-Do Backend API
@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():

    try:
        data = request.get_json(silent=True) or request.form

        item_name = data.get('itemName')
        item_description = data.get('itemDescription')

        if not item_name or not item_description:
            return jsonify({"error": "Both fields are required"}), 400

        client.admin.command('ping')

        todo_data = {
            "itemName": item_name,
            "itemDescription": item_description
        }

        todo_collection.insert_one(todo_data)

        return jsonify({
            "message": "To-Do item submitted successfully"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
        
if __name__ == '__main__':
    app.run(debug=True)

    