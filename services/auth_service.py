import pandas as pd, hashlib

def hash_pw(pw: str):
    return hashlib.sha256(pw.encode()).hexdigest()

def authenticate(user, pw):
    users = pd.read_csv("data/users.csv")
    rec = users[users["user_id"] == user]

    if rec.empty:
        return None

    print (hash_pw(pw))
    if rec.iloc[0]["password_hash"] == hash_pw(pw):
        return rec.iloc[0].to_dict()

    return None