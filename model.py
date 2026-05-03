import pandas as pd
import numpy as np
import re
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from scipy.sparse import hstack

# ================= LOAD DATA =================
data = pd.read_csv("emails.csv")

# ================= CLEAN DATA =================
data.drop_duplicates(inplace=True)
data.dropna(inplace=True)

# Convert labels → 0 (safe) / 1 (spam)
data['label'] = data['label'].map({
    'spam': 1,
    'ham': 0,
    'safe': 0
})

print("📊 Label Count:\n", data['label'].value_counts())

# ================= TEXT CLEANING =================
def clean_text(text):
    text = text.lower()
    text = re.sub(r"http\S+", "url", text)   # replace links
    text = re.sub(r"\d+", "", text)          # remove numbers
    text = re.sub(r"[^\w\s]", "", text)      # remove punctuation
    return text

data['text'] = data['text'].apply(clean_text)

# ================= FEATURES =================
X = data['text']
y = data['label']

# 🔥 TF-IDF (UPGRADED)
vectorizer = TfidfVectorizer(
    stop_words='english',
    ngram_range=(1,3),   # uni + bi + tri-grams
    max_features=10000,
    min_df=2,
    max_df=0.9
)

X_vect = vectorizer.fit_transform(X)

# ================= EXTRA FEATURES =================
def extra_features(text):
    text = text.lower()
    return [
        1 if "http" in text else 0,
        1 if "www" in text else 0,
        1 if "urgent" in text else 0,
        1 if "password" in text else 0,
        1 if "click" in text else 0,
        1 if "verify" in text else 0,
        len(text)
    ]

X_extra = np.array([extra_features(t) for t in X])

# Combine TF-IDF + manual features
X_combined = hstack([X_vect, X_extra])

# ================= SPLIT =================
X_train, X_test, y_train, y_test = train_test_split(
    X_combined,
    y,
    test_size=0.2,
    stratify=y,   # 🔥 important
    random_state=42
)

# ================= MODEL =================
model = LogisticRegression(
    max_iter=500,
    C=2
)

model.fit(X_train, y_train)

# ================= EVALUATION =================
pred = model.predict(X_test)

accuracy = accuracy_score(y_test, pred)
print("🎯 Accuracy:", accuracy)

# ================= SAVE =================
pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(vectorizer, open("vectorizer.pkl", "wb"))

print("✅ Model trained and saved successfully!")