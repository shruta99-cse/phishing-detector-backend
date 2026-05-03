import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pickle

# SAMPLE DATA (you can expand later)
data = {
    "text": [
        "Win lottery now",
        "Claim free money click here",
        "Urgent account blocked login",
        "Meeting scheduled tomorrow",
        "Project submission received",
        "Internship application approved",
        "Free prize waiting click link",
        "Bank OTP required urgently",
        "Team meeting at 3 PM",
        "Assignment submitted successfully"
    ],
    "label": [1,1,1,0,0,0,1,1,0,0]
}

df = pd.DataFrame(data)

X = df["text"]
y = df["label"]

# IMPORTANT: FIXED vectorizer
vectorizer = TfidfVectorizer(stop_words="english", max_features=500)

X_vec = vectorizer.fit_transform(X)

# model
model = LogisticRegression()
model.fit(X_vec, y)

# save
pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(vectorizer, open("vectorizer.pkl", "wb"))

print("✅ Model + Vectorizer trained together successfully")