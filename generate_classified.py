# import pandas as pd

# # Load dataset
# df = pd.read_csv("Dataset_Fintech.csv")

# # Ensure User_ID is string
# df["User_ID"] = df["User_ID"].astype(str).str.strip()

# # Classification function
# def classify_transaction(merchant: str) -> str:
#     merchant = str(merchant).lower()

#     if any(x in merchant for x in [
#         "zomato", "swiggy", "dineout", "domino", "pizza",
#         "chat centre", "akshay", "hotel", "restaurant",
#         "khaugalli", "khau", "lunch", "cafe", "coffee",
#         "snacks", "biryani", "burger", "sandwich", "pasta",
#         "ice cream", "tea", "breakfast", "dinner", "bakery", "dosa", "idli"
#     ]):
#         return "Food"

#     elif any(x in merchant for x in [
#         "uber", "ola", "rapido", "taxi", "bus", "train", "metro", "cab",
#         "auto rickshaw", "flight", "airline", "railway", "station", "ticket",
#         "pickup", "drop", "ride share"
#     ]):
#         return "Transportation"

#     elif any(x in merchant for x in [
#         "amazon", "flipkart", "myntra", "ajio", "westside",
#         "shoppers stop", "d-mart", "bigbasket", "groceries", "mall",""
#         "clothes", "footwear", "electronics", "gadgets", "appliances",
#         "supermarket", "store", "shopping cart", "online shopping", "fashion"
#     ]):
#         return "Shopping"

#     elif any(x in merchant for x in [
#         "electricity", "water", "gas", "internet", "vodafone",
#         "bsnl", "sbi bank", "bescom", "tata power", "bajaj finserv",
#         "billing", "utilities", "bill payment", "recharge", "broadband",
#         "mobile plan", "phone bill", "loan", "emi", "insurance"
#     ]):
#         return "Utilities"

#     elif any(x in merchant for x in [
#         "movie", "cinema", "spotify", "pvr", "netflix", "bookmyshow",
#         "concert", "event", "music", "theatre", "dance", "festival",
#         "game", "sports", "match", "television", "web series", "karaoke"
#     ]):
#         return "Entertainment"

#     elif any(x in merchant for x in [
#         "wagh", "education", "institute", "exam", "school", "college",
#         "kkwagh", "k k wagh", "fees", "tuition", "lecture", "assignment",
#         "semester", "department", "professor", "faculty", "course", "study",
#         "admission", "results", "workshop"
#     ]):
#         return "Education"

#     elif any(x in merchant for x in [
#         "siddhi", "rucha", "gift", "present", "surprise",
#         "anniversary", "birthday", "flowers", "chocolates", "cards",
#         "voucher", "coupon", "handmade", "teddy bear", "decorative", "party"
#     ]):
#         return "Gifts"

#     elif any(x in merchant for x in [
#         "medico", "1mg", "pharmacy", "oceania", "nandini",
#         "cosmetics", "skincare", "salon", "spa", "haircut", "makeup",
#         "nail care", "cream", "shampoo", "soap", "dental", "toothpaste",
#         "vitamins", "supplements"
#     ]):
#         return "Personal Care"

#     elif any(x in merchant for x in [
#         "iocl", "bpcl", "hpcl", "petrol", "fuel", "diesel", "gasoline",
#         "cng", "lpg", "oil", "fuel station", "charging station"
#     ]):
#         return "Fuel"

#     elif any(x in merchant for x in [
#         "gold", "jewel", "jewelry", "jewellery", "karat", "22kt", "24kt",
#         "tanishq", "malabar", "kalyan", "tribhovandas", "pc jeweller", "pcjeweller",
#         "kirtilal", "joyalukkas", "bhima", "senco",
#         "stocks", "mutual funds", "investment", "portfolio", "shares",
#         "bonds", "real estate", "property", "crypto", "bitcoin", "ethereum",
#         "recurring deposit", "fixed deposit"
#     ]):
#         return "Investment"

#     else:
#         return "Other"


# # Apply classification
# df["Predicted_Category"] = df["Merchant/Source"].apply(classify_transaction)

# # Keep only the columns needed for dashboard
# df_classified = df[["Transaction_ID","User_ID","Merchant/Source","Amount","Date/Timestamp","Predicted_Category"]]

# # Save to CSV
# df_classified.to_csv("classified_transactions.csv", index=False)

# print("classified_transactions.csv created successfully!")


import pandas as pd

# Load dataset
df = pd.read_csv("Dataset_Fintech.csv")

# Ensure User_ID is string
df["User_ID"] = df["User_ID"].astype(str).str.strip()

# Classification function
def classify_transaction(merchant: str) -> str:
    merchant = str(merchant).lower()

    if any(x.lower() in merchant for x in [
        "zomato", "swiggy", "dineout", "domino", "pizza","Laxmi General Stores","SKY LIGHT CAFE",
        "shri varada tea and snacks", "peruchi wadi", "karans khau galli","SAI BHUJIYA KON AND CHAT BHANDAR",
        "sayantara", "moon light resto", "chat centre", "akshay", "hotel","Sai Dabeli and Sandwitch Center"
        "restaurant", "jai mata di south indian", "royal bakers and sweets","KARMVEER AMRUTTULYA",
        "the juice farm", "prabhat tea depot", "khaugalli", "khau", "lunch","Panchakrushna Kirana",
        "cafe", "coffee", "balaji krupa kirana", "gaikwad dairy","SWEET CRAVING BAKERY","Golden Street Cafe",
        "shree balaji juies center", "golus foods", "snacks", "biryani","MES CANTEEN ACCOUNT","HAPPY HOUR CAFE AND RESTRO",
        "burger", "sandwich", "pasta", "akshay chat centre", "hotel saikrupa","COLDRINKS","Sahyadri Amrutulya","Friendship restaurant",
        "golus roll", "ice cream", "tea", "breakfast", "dinner", "bakery","Royal Baker's" ,
        "dosa", "idli", "gp chat bhandar" , "Prasad Snacks","Sairatna Super Market","Navrang Sweets","MC DONALDS"
    ]):
        return "Food"

    elif any(x.lower() in merchant for x in [
        "uber", "ola", "rapido", "taxi", "bus", "train", "metro", "cab",
        "auto rickshaw", "flight", "airline", "railway", "station", "ticket",
        "pickup", "drop", "ride share"
    ]):
        return "Transportation"

    elif any(x.lower() in merchant for x in [
        "amazon", "flipkart", "myntra", "ajio", "westside", "pooja textile market 2",
        "shoppers stop", "d-mart", "bigbasket", "groceries", "mall","Maya Nx",
        "ambika collection", "datta footwear", "avenue supermarts ltd",
        "clothes", "footwear", "electronics", "gadgets", "appliances","Anand Cloth Stores",
        "supermarket", "store", "shopping cart", "online shopping", "fashion"
    ]):
        return "Shopping"

    elif any(x.lower() in merchant for x in [
        "electricity", "water", "gas", "internet", "vodafone", "mobile recharged",
        "bsnl", "sbi bank", "bescom", "tata power", "bajaj finserv", "shubh alankar",
        "billing", "utilities", "bill payment", "recharge", "broadband","Google Pay","Google",
        "mobile plan", "phone bill", "loan", "emi", "insurance","PhonePe"
    ]):
        return "Utilities"

    elif any(x.lower() in merchant for x in [
        "movie", "cinema", "spotify", "pvr", "netflix", "bookmyshow",
        "concert", "event", "music", "theatre", "dance", "festival","KukuFM",
        "game", "sports", "match", "television", "web series", "karaoke"
    ]):
        return "Entertainment"

    elif any(x.lower() in merchant for x in [
        "wagh", "education", "institute", "exam", "school", "college","Jai Mata Di","RUTUJA XEROX AND GENERAL STORES",
        "kkwagh", "k k wagh", "fees", "tuition", "lecture", "assignment","Mahadev Xerox",
        "semester", "department", "professor", "faculty", "course", "study",
        "admission", "results", "workshop", "aditya xerox and stationery",
        "new india book house", "kk wagh institute of engineering education and research exam"
    ]):
        return "Education"

    elif any(x.lower() in merchant for x in [
        "siddhi", "rucha", "gift", "present", "surprise", "anniversary",
        "birthday", "flowers", "chocolates", "cards", "voucher", "coupon",
        "handmade", "teddy bear", "decorative", "party"
    ]):
        return "Gifts"

    elif any(x.lower() in merchant for x in [
        "medico", "1mg", "pharmacy", "oceania", "nandini", "beauty & style launch",
        "cosmetics", "skincare", "salon", "spa", "haircut", "makeup","Shital Medical and General Stores",
        "nail care", "cream", "shampoo", "soap", "dental", "toothpaste",
        "vitamins", "supplements", "ankush nandu jadhav", "navinya medicals",
        "smile dental clinic"
    ]):
        return "Personal Care"

    elif any(x.lower() in merchant for x in [
        "iocl", "bpcl", "hpcl", "petrol", "fuel", "diesel", "gasoline",
        "cng", "lpg", "oil", "fuel station", "charging station"
    ]):
        return "Fuel"

    elif any(x.lower() in merchant for x in [
        "gold", "jewel", "jewelry", "jewellery", "karat", "22kt", "24kt",
        "tanishq", "malabar", "kalyan", "tribhovandas", "pc jeweller",
        "kirtilal", "joyalukkas", "bhima", "senco", "stocks", "mutual funds",
        "investment", "portfolio", "shares", "bonds", "real estate",
        "property", "crypto", "bitcoin", "ethereum", "recurring deposit",
        "fixed deposit"
    ]):
        return "Investment"

    else:
        return "Other"

# Apply classification
df["Predicted_Category"] = df["Merchant/Source"].apply(classify_transaction)

# Keep only the columns needed for dashboard
df_classified = df[["Transaction_ID","User_ID","Merchant/Source","Amount","Date/Timestamp","Predicted_Category"]]

# Save to CSV
df_classified.to_csv("classified_transactions.csv", index=False)

print("classified_transactions.csv created successfully!")