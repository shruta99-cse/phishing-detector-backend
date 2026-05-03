from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import mysql.connector
import numpy as np

app = Flask(__name__)
CORS(app)

# ================= DATABASE =================
try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",   # change this
        database="phishing_db"
    )
    cursor = db.cursor()
    print("✅ Database Connected")
except Exception as e:
    print("❌ DB ERROR:", e)
    db = None
    cursor = None


# ================= ML MODEL =================
try:
    model = pickle.load(open("model.pkl", "rb"))
    vectorizer = pickle.load(open("vectorizer.pkl", "rb"))
    print("✅ Model Loaded")
except Exception as e:
    print("❌ MODEL ERROR:", e)
    model = None
    vectorizer = None


# ================= HOME =================
@app.route("/")
def home():
    return "Phishing Detection API Running 🚀"


# ================= LOGIN =================
@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()

        email = data.get("email")
        password = data.get("password")

        cursor.execute(
            "SELECT id, email FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()

        if user:
            return jsonify({
                "user": {
                    "id": user[0],
                    "email": user[1]
                }
            })

        return jsonify({"error": "Invalid credentials"}), 401

    except Exception as e:
        print("LOGIN ERROR:", e)
        return jsonify({"error": str(e)}), 500


# ================= PREDICT EMAIL =================
@app.route("/predict", methods=["POST"])
def predict():
    try:
        if model is None or vectorizer is None:
            return jsonify({"error": "Model not loaded"}), 500

        data = request.get_json()

        text = (data.get("text") or "").strip()
        user_id = data.get("user_id")

        if not text:
            return jsonify({"error": "Empty email text"}), 400

        if not user_id:
            return jsonify({"error": "User not logged in"}), 400

        # VECTORIZE
        vect = vectorizer.transform([text])

        # PREDICT
        pred = model.predict(vect)[0]

        # PROBABILITY
        try:
            probs = model.predict_proba(vect)[0]
            confidence = round(float(np.max(probs)) * 100, 2)
        except:
            confidence = 85.0

        # LABEL FIX
        try:
            pred = int(pred)
        except:
            pred = 1 if str(pred).lower() == "spam" else 0

        label = "spam" if pred == 1 else "safe"

        # RULE BOOST
        text_lower = text.lower()

        spam_words = ["lottery", "win", "urgent", "click here", "free money"]
        safe_words = ["meeting", "project", "report", "internship"]

        if any(word in text_lower for word in spam_words):
            label = "spam"
            confidence = max(confidence, 90)

        if any(word in text_lower for word in safe_words):
            label = "safe"
            confidence = max(confidence - 10, 50)

        # EXPLANATION
        if label == "spam":
            explanation = "🚨 Suspicious email detected (phishing/spam patterns found)."
        else:
            explanation = "✅ Safe email with normal content."

        # SAVE TO DB
        try:
            if cursor:
                cursor.execute(
                    """
                    INSERT INTO predictions (user_id, email_text, prediction, model, confidence)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (user_id, text, label, "ML Model", float(confidence))
                )
                db.commit()
        except Exception as e:
            print("DB INSERT ERROR:", e)

        return jsonify({
            "prediction": label,
            "confidence": confidence,
            "explanation": explanation
        })

    except Exception as e:
        print("PREDICT ERROR:", e)
        return jsonify({"error": str(e)}), 500


# ================= ANALYTICS =================
@app.route("/analytics/<int:user_id>")
def analytics(user_id):
    try:
        cursor.execute("""
            SELECT prediction, COUNT(*)
            FROM predictions
            WHERE user_id=%s
            GROUP BY prediction
        """, (user_id,))

        rows = cursor.fetchall()

        spam = 0
        safe = 0

        for r in rows:
            if r[0] == "spam":
                spam = r[1]
            else:
                safe = r[1]

        return jsonify({
            "spam": spam,
            "safe": safe
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= RECENT SCANS =================
@app.route("/recent/<int:user_id>")
def recent(user_id):
    try:
        cursor.execute("""
            SELECT email_text, prediction
            FROM predictions
            WHERE user_id=%s
            ORDER BY id DESC
            LIMIT 10
        """, (user_id,))

        rows = cursor.fetchall()

        return jsonify([
            {
                "email_text": r[0],
                "prediction": r[1]
            }
            for r in rows
        ])

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= RUN SERVER =================
if __name__ == "__main__":
    app.run(debug=True)