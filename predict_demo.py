# # predict_demo.py
# import os
# import pandas as pd
# import re
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.linear_model import LogisticRegression
# from sklearn.preprocessing import StandardScaler
# from scipy.sparse import hstack

# # ---------------------------
# # Helper functions
# # ---------------------------
# def normalize_text(s):
#     if pd.isna(s) or not str(s).strip():
#         return "unknown"
#     s = str(s).lower()
#     s = re.sub(r"[^a-z0-9\s]", " ", s)
#     return s.strip()

# # ✅ Updated RULES with real merchants
# RULES = {
#     "Food": [
#         r"zomato", r"swiggy", r"dineout", r"domino", r"pizza",
#         r"chat\s*centre", r"akshay", r"hotel", r"restaurant",
#         r"khaugalli", r"khau", r"lunch", r"cafe", r"coffee",
#         r"snacks", r"biryani", r"burger", r"sandwich", r"pasta",
#         r"ice\s*cream", r"tea", r"breakfast", r"dinner", r"fast\s*food",
#         r"juice", r"smoothie", r"bakery", r"dosa", r"idli", r"vada"
#     ],
#     "Transportation": [
#         r"uber", r"ola", r"rapido", r"taxi", r"bpcl", r"iocl",
#         r"bus", r"train", r"metro", r"cab", r"auto\s*rickshaw",
#         r"flight", r"airline", r"railway", r"station", r"ticket",
#         r"fuel", r"petrol", r"diesel", r"car\s*rental", r"bike\s*rental",
#         r"pickup", r"drop", r"ride\s*share"
#     ],
#     "Shopping": [
#         r"amazon", r"flipkart", r"myntra", r"ajio", r"westside",
#         r"shoppers\s*stop", r"d-mart", r"bigbasket", r"groceries", r"mall",
#         r"clothes", r"footwear", r"electronics", r"gadgets", r"appliances",
#         r"supermarket", r"store", r"sale", r"discount", r"offer",
#         r"shopping\s*cart", r"online\s*shopping", r"fashion", r"accessories"
#     ],
#     "Utilities": [
#         r"electricity", r"water", r"gas", r"internet", r"vodafone",
#         r"bsnl", r"sbi\s*bank", r"bescom", r"tata\s*power", r"bajaj\s*finserv",
#         r"billing", r"utilities", r"bill\s*payment", r"recharge",
#         r"subscription", r"connection", r"broadband", r"mobile\s*plan",
#         r"phone\s*bill", r"credit\s*card", r"loan", r"EMI", r"insurance"
#     ],
#     "Entertainment": [
#         r"movie", r"cinema", r"spotify", r"pvr", r"netflix",
#         r"bookmyshow", r"concert", r"event", r"music", r"theatre",
#         r"dance", r"festival", r"game", r"sports", r"match",
#         r"television", r"web\s*series", r"karaoke", r"comedy", r"festival",
#         r"play", r"opera", r"art\s*exhibition"
#     ],
#     "Education": [
#         r"wagh", r"education", r"institute", r"exam", r"school", r"college",
#         r"kkwagh", r"K\s*K\s*Wagh", r"FEES", r"tuition", r"lecture", r"assignment",
#         r"semester", r"department", r"professor", r"faculty", r"course",
#         r"syllabus", r"study", r"exam\s*fees", r"admission", r"results",
#         r"classes", r"workshop"
#     ],
#     "Gifts": [
#         r"siddhi", r"rucha", r"gift", r"present", r"surprise",
#         r"anniversary", r"birthday", r"flowers", r"chocolates", r"cards",
#         r"voucher", r"coupon", r"handmade", r"teddy\s*bear", r"jewellery\s*gift",
#         r"decorative", r"party\s*favors", r"celebration", r"memorable", r"token"
#     ],
#     "Personal Care": [
#         r"medico", r"1mg", r"pharmacy", r"oceania", r"nandini",
#         r"cosmetics", r"skincare", r"salon", r"spa",
#         r"haircut", r"hair\s*care", r"makeup", r"nail\s*care",
#         r"face\s*pack", r"lotion", r"cream", r"shampoo", r"soap",
#         r"dental", r"toothpaste", r"toothbrush", r"vitamins", r"supplements"
#     ],
#     "Fuel": [
#         r"iocl", r"bpcl", r"hpcl", r"petrol", r"fuel", r"diesel",
#         r"gasoline", r"lubricant", r"charging\s*station", r"CNG", r"LPG",
#         r"oil", r"tank", r"fuel\s*station"
#     ],
#     "Investment": [
#         r"gold", r"jewel", r"jewelry", r"JEWELRY", r"jewellery", r"karat", r"karats", r"22kt", r"24kt",
#         r"tanishq", r"malabar", r"kalyan", r"tribhovandas", r"pc jeweller", r"pcjeweller",
#         r"kalyan jewellers", r"kirtilal", r"joyalukkas", r"bhima", r"alukkas", r"senco",
#         r"stocks", r"mutual\s*funds", r"investment", r"portfolio", r"shares",
#         r"bonds", r"real\s*estate", r"property", r"crypto", r"bitcoin",
#         r"ethereum", r"nsci", r"recurring\s*deposit", r"fixed\s*deposit"
#     ]
# }

# CATEGORIES = list(RULES.keys()) + ["Other"]

# def apply_rules(text):
#     for category, patterns in RULES.items():
#         for pat in patterns:
#             try:
#                 if re.search(pat, text, flags=re.IGNORECASE):
#                     return category
#             except re.error:
#                 # If a pattern is invalid, skip it
#                 continue
#     return "Other"

# # ---------------------------
# # Main function
# # ---------------------------
# def classify_transactions(input_csv_path, output_csv_path="classified_transactions.csv", plot=False):
#     df = pd.read_csv(input_csv_path)
#     if df.empty:
#         print(f"⚠️ Input CSV '{input_csv_path}' is empty. Skipping classification.")
#         df_out = df[["Transaction_ID", "User_ID", "Merchant/Source", "Amount", "Date/Timestamp"]].copy()
#         df_out["Predicted_Category"] = pd.Series(dtype=str)
#         df_out.to_csv(output_csv_path, index=False)
#         print(f"✅ Empty output CSV saved as '{output_csv_path}'")
#         return

#     df = df[["Transaction_ID", "User_ID", "Merchant/Source", "Amount", "Date/Timestamp"]].dropna()
#     df["Merchant/Source"] = df["Merchant/Source"].apply(normalize_text)
#     df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
#     df["Date/Timestamp"] = pd.to_datetime(df["Date/Timestamp"], errors="coerce")
#     df["hour"] = df["Date/Timestamp"].dt.hour.fillna(-1).astype(int)
#     df["dayofweek"] = df["Date/Timestamp"].dt.dayofweek.fillna(-1).astype(int)
#     df["Rule_Category"] = df["Merchant/Source"].apply(apply_rules)

#     # Only run ML if multiple categories exist
#     y = df["Rule_Category"]
#     if len(set(y)) > 1:
#         try:
#             tfidf = TfidfVectorizer(ngram_range=(1,2), min_df=1, max_features=2000)
#             X_text = tfidf.fit_transform(df["Merchant/Source"])
#             scaler = StandardScaler(with_mean=False)
#             X_num = scaler.fit_transform(df[["Amount", "hour", "dayofweek"]])
#             X = hstack([X_text, X_num])
#             clf = LogisticRegression(max_iter=2000, class_weight="balanced")
#             clf.fit(X, y)
#             df["Predicted_Category"] = clf.predict(X)
#         except ValueError as e:
#             print("⚠️ ML error:", e)
#             df["Predicted_Category"] = y
#     else:
#         df["Predicted_Category"] = y

#     df_out = df[["Transaction_ID", "User_ID", "Merchant/Source", "Amount", "Date/Timestamp", "Predicted_Category"]]
#     df_out.to_csv(output_csv_path, index=False)
#     print(f"\n✅ Classification complete. Output saved as '{output_csv_path}'")



# predict_demo.py
import os
import pandas as pd
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from scipy.sparse import hstack

# ---------------------------
# Helper functions
# ---------------------------
def normalize_text(s):
    if pd.isna(s) or not str(s).strip():
        return "unknown"
    s = str(s).lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return s.strip()

# ✅ Updated RULES with real merchants
# rules_regex.py
RULES = {
    "Food": [
        r"zomato", r"swiggy", r"dineout", r"domino", r"pizza",r"Laxmi General Stores",
        r"chat\s*centre", r"akshay", r"hotel", r"restaurant",r"Shital Medical and General Stores",
        r"khaugalli", r"khau", r"lunch", r"cafe", r"coffee",r"SAI BHUJIYA KON AND CHAT BHANDAR",
        r"snacks", r"biryani", r"burger", r"sandwich", r"pasta",r"Sai Dabeli and Sandwitch Center"
        r"ice\s*cream", r"tea", r"breakfast", r"dinner", r"fast\s*food",r"MES CANTEEN ACCOUNT",
        r"juice", r"smoothie", r"bakery", r"dosa", r"idli", r"vada",r"KARMVEER AMRUTTULYA",
        r"SHRI VARADA TEA AND SNACKS", r"Peruchi Wadi", r"KARANS KHAU GALLI",r"SWEET CRAVING BAKERY",
        r"SAYANTARA", r"MOON LIGHT RESTO", r"Jai Mata DI South Indian",r"COLD DRINKS",
        r"ROYAL BAKERS AND SWEETS", r"The Juice Farm", r"Prabhat Tea Depot",r"MC DONALDS",
        r"Balaji Krupa Kirana", r"Gaikwad Dairy", r"Shree Balaji Juies Center",r"Navrang Sweets",r"Golden Street Cafe" ,
        r"GOLUS FOODS", r"akshay chat centre", r"Hotel Saikrupa",r"Royal Baker's",r"SKY LIGHT CAFE",r"Sahyadri Amrutulya",r"HAPPY HOUR CAFE AND RESTRO",
        r"GOLUS ROLL", r"GP CHAT BHANDAR",r"Prasad Snacks", r"Sairatna Super Market",r"Panchakrushna Kirana",r"Friendship restaurant"
    ],

    "Transportation": [
        r"uber", r"ola", r"rapido", r"taxi", r"bpcl", r"iocl",
        r"bus", r"train", r"metro", r"cab", r"auto\s*rickshaw",
        r"flight", r"airline", r"railway", r"station", r"ticket",
        r"fuel", r"petrol", r"diesel", r"car\s*rental", r"bike\s*rental",
        r"pickup", r"drop", r"ride\s*share"
    ],

    "Shopping": [
        r"amazon", r"flipkart", r"myntra", r"ajio", r"westside",r"Maya Nx",r"Anand Cloth Stores",
        r"shoppers\s*stop", r"d-mart", r"bigbasket", r"groceries", r"mall",
        r"clothes", r"footwear", r"electronics", r"gadgets", r"appliances",
        r"supermarket", r"store", r"sale", r"discount", r"offer",
        r"shopping\s*cart", r"online\s*shopping", r"fashion", r"accessories",
        r"Pooja textile market 2", r"AMBIKA COLLECTION", r"DATTA FOOTWEAR",
        r"AVENUE SUPERMARTS LTD"
    ],

    "Utilities": [
        r"electricity", r"water", r"gas", r"internet", r"vodafone",
        r"bsnl", r"sbi\s*bank", r"bescom", r"tata\s*power", r"bajaj\s*finserv",
        r"billing", r"utilities", r"bill\s*payment", r"recharge",
        r"subscription", r"connection", r"broadband", r"mobile\s*plan",
        r"phone\s*bill", r"loan", r"EMI", r"insurance",
        r"Mobile recharged", r"SHUBH ALANKAR",r"PhonePe",r"Google Pay",r"Google"
    ],

    "Entertainment": [
        r"movie", r"cinema", r"spotify", r"pvr", r"netflix",
        r"bookmyshow", r"concert", r"event", r"music", r"theatre",
        r"dance", r"festival", r"game", r"sports", r"match",
        r"television", r"web\s*series", r"karaoke", r"comedy", r"opera",r"KukuFM"
    ],

    "Education": [
        r"wagh", r"education", r"institute", r"exam", r"school", r"college",r"Jai Mata Di",
        r"kkwagh", r"K\s*K\s*Wagh", r"FEES", r"tuition", r"lecture", r"assignment",
        r"semester", r"department", r"professor", r"faculty", r"course",
        r"syllabus", r"study", r"exam\s*fees", r"admission", r"results",r"RUTUJA XEROX AND GENERAL STORES",
        r"classes", r"workshop", r"Aditya Xerox and stationery",r"Mahadev Xerox",
        r"New India Book House", r"KK WAGH INSTITUTE OF ENGINEERING EDUCATION AND RESEARCH EXAM"
    ],

    "Gifts": [
        r"siddhi", r"rucha", r"gift", r"present", r"surprise",
        r"anniversary", r"birthday", r"flowers", r"chocolates", r"cards",
        r"voucher", r"coupon", r"handmade", r"teddy\s*bear", r"decorative",
        r"party\s*favors", r"celebration", r"memorable", r"token"
    ],

    "Personal Care": [
        r"medico", r"1mg", r"pharmacy", r"oceania", r"nandini",
        r"cosmetics", r"skincare", r"salon", r"spa",r"Shital Medical and General Stores",
        r"haircut", r"makeup", r"nail\s*care", r"cream",
        r"shampoo", r"soap", r"dental", r"toothpaste",
        r"vitamins", r"supplements", r"Navinya medicalS",
        r"Smile Dental Clinic", r"ANKUSH NANDU JADHAV"
    ],

    "Fuel": [
        r"iocl", r"bpcl", r"hpcl", r"petrol", r"fuel", r"diesel",
        r"gasoline", r"lubricant", r"charging\s*station", r"CNG", r"LPG",
        r"oil", r"tank", r"fuel\s*station"
    ],

    "Investment": [
        r"gold", r"jewel", r"jewelry", r"jewellery", r"karat", r"22kt", r"24kt",
        r"tanishq", r"malabar", r"kalyan", r"tribhovandas", r"pc jeweller",
        r"kirtilal", r"joyalukkas", r"bhima", r"senco",
        r"stocks", r"mutual\s*funds", r"investment", r"portfolio", r"shares",
        r"bonds", r"real\s*estate", r"property", r"crypto", r"bitcoin", r"ethereum",
        r"recurring\s*deposit", r"fixed\s*deposit"
    ]
}


CATEGORIES = list(RULES.keys()) + ["Other"]

def apply_rules(text):
    for category, patterns in RULES.items():
        for pat in patterns:
            try:
                if re.search(pat, text, flags=re.IGNORECASE):
                    return category
            except re.error:
                # If a pattern is invalid, skip it
                continue
    return "Other"

# ---------------------------
# Main function
# ---------------------------
def classify_transactions(input_csv_path, output_csv_path="classified_transactions.csv", plot=False):
    df = pd.read_csv(input_csv_path)
    if df.empty:
        print(f"⚠ Input CSV '{input_csv_path}' is empty. Skipping classification.")
        df_out = df[["Transaction_ID", "User_ID", "Merchant/Source", "Amount", "Date/Timestamp"]].copy()
        df_out["Predicted_Category"] = pd.Series(dtype=str)
        df_out.to_csv(output_csv_path, index=False)
        print(f"✅ Empty output CSV saved as '{output_csv_path}'")
        return

    df = df[["Transaction_ID", "User_ID", "Merchant/Source", "Amount", "Date/Timestamp"]].dropna()
    df["Merchant/Source"] = df["Merchant/Source"].apply(normalize_text)
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
    df["Date/Timestamp"] = pd.to_datetime(df["Date/Timestamp"], errors="coerce")
    df["hour"] = df["Date/Timestamp"].dt.hour.fillna(-1).astype(int)
    df["dayofweek"] = df["Date/Timestamp"].dt.dayofweek.fillna(-1).astype(int)
    df["Rule_Category"] = df["Merchant/Source"].apply(apply_rules)

    # Only run ML if multiple categories exist
    y = df["Rule_Category"]
    if len(set(y)) > 1:
        try:
            tfidf = TfidfVectorizer(ngram_range=(1,2), min_df=1, max_features=2000)
            X_text = tfidf.fit_transform(df["Merchant/Source"])
            scaler = StandardScaler(with_mean=False)
            X_num = scaler.fit_transform(df[["Amount", "hour", "dayofweek"]])
            X = hstack([X_text, X_num])
            clf = LogisticRegression(max_iter=2000, class_weight="balanced")
            clf.fit(X, y)
            df["Predicted_Category"] = clf.predict(X)
        except ValueError as e:
            print("⚠ ML error:", e)
            df["Predicted_Category"] = y
    else:
        df["Predicted_Category"] = y

    df_out = df[["Transaction_ID", "User_ID", "Merchant/Source", "Amount", "Date/Timestamp", "Predicted_Category"]]
    df_out.to_csv(output_csv_path, index=False)
    print(f"\n✅ Classification complete. Output saved as '{output_csv_path}'")