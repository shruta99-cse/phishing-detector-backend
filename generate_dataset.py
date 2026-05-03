import pandas as pd
import random

# ================= SPAM TEMPLATES =================
spam_templates = [
    "Congratulations! You won ₹{amount}. Click here {link}",
    "Urgent: Your account is blocked. Verify now {link}",
    "Claim your free {item} now. Limited time offer!",
    "Your bank account needs verification immediately",
    "Reset your password using this link {link}",
    "You are selected for a prize. Send OTP now",
    "Win cash instantly! Click here {link}",
    "Your PayPal account is limited. Update now",
    "Free Amazon voucher available. Claim now",
    "Security alert: login attempt detected. Verify immediately",
    "Your account will be suspended unless you act now",
    "Limited time deal! Grab your reward now",
    "Your KYC is incomplete. Submit details immediately",
    "Unusual activity detected. Confirm your identity now",
    "Claim your cashback reward instantly",
    "Verify your email account immediately",
    "You have been selected as a lucky winner",
    "Act now to avoid account deactivation",
    "Your credit card has been blocked. Reactivate now",
    "Important: Update your billing information now"
]

# ================= SAFE TEMPLATES =================
safe_templates = [
    "Dear {name}, your internship application has been received.",
    "Meeting scheduled at {time} tomorrow.",
    "Your order #{id} has been delivered successfully.",
    "Please review the attached document.",
    "Your payment of ₹{amount} has been processed.",
    "Project deadline extended to next week.",
    "Your class has been rescheduled.",
    "Thank you for attending the workshop.",
    "Your subscription is active.",
    "We will get back to you shortly.",
    "Your interview is scheduled at {time}.",
    "Your report has been successfully submitted.",
    "Please join the meeting at {time}.",
    "Your parcel will arrive soon.",
    "Thanks for your application, {name}.",
    "Your booking is confirmed.",
    "Kindly check the updated schedule.",
    "Reminder: meeting at {time}.",
    "Team discussion planned tomorrow.",
    "Your request has been approved."
]

# ================= RANDOM DATA =================
names = ["Shruti", "Rahul", "Priya", "Amit", "Sneha"]
items = ["gift card", "iPhone", "voucher", "reward"]
links = ["http://fake.com", "http://verify-now.com", "http://secure-login.net"]

data = []

# ================= GENERATE SPAM =================
for _ in range(300):
    text = random.choice(spam_templates).format(
        amount=random.randint(1000, 50000),
        link=random.choice(links),
        item=random.choice(items)
    )
    data.append([text, "spam"])

# ================= GENERATE SAFE =================
for _ in range(300):
    time_value = (
        f"{random.randint(9,11)} AM"
        if random.random() < 0.5
        else f"{random.randint(1,6)} PM"
    )

    text = random.choice(safe_templates).format(
        name=random.choice(names),
        time=time_value,
        id=random.randint(1000, 9999),
        amount=random.randint(100, 5000)
    )
    data.append([text, "ham"])

# ================= CREATE DATAFRAME =================
df = pd.DataFrame(data, columns=["text", "label"])

# Shuffle dataset
df = df.sample(frac=1).reset_index(drop=True)

# ================= SAVE FILE =================
df.to_csv("emails.csv", index=False)

print("✅ 600 email dataset generated successfully!")