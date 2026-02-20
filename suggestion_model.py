import os
import pandas as pd
import json

BUDGET_RULES = {'needs':0.5,'wants':0.3,'savings_investments':0.2}
DASHBOARD_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)),"dashboard_data.json")

def generate_suggestions(user_folder, user_id):
    classified_csv = os.path.join(user_folder,"classified_transactions.csv")
    categories = ['Shopping','Transportation','Rent','Food','Travel','Savings','Investment','Education','Grocery','Personal Care','Entertainment']
    
    # Read transactions
    if os.path.exists(classified_csv):
        df = pd.read_csv(classified_csv)
        user_df = df[df["User_ID"]==user_id] if 'User_ID' in df.columns else df
        actual_categories = user_df.groupby("Predicted_Category")["Amount"].sum().to_dict()
    else:
        actual_categories = {}

    # Monthly income estimation
    monthly_income = user_df['Amount'].sum()*2 if not user_df.empty else 50000

    # Cluster-based suggestion
    cluster = "Saver" if monthly_income>50000 else "Spender"
    needs = BUDGET_RULES['needs']*monthly_income
    wants = BUDGET_RULES['wants']*monthly_income
    savings_invest = BUDGET_RULES['savings_investments']*monthly_income

    suggested = {
        'Shopping': wants*0.33,
        'Transportation': needs*0.15,
        'Rent': needs*0.25,
        'Food': needs*0.20,
        'Travel': wants*0.33,
        'Savings': savings_invest*0.5,
        'Investment': savings_invest*0.5,
        'Education': needs*0.15,
        'Grocery': needs*0.15,
        'Personal Care': needs*0.1,
        'Entertainment': wants*0.34
    }

    # Load existing dashboard JSON
    if os.path.exists(DASHBOARD_JSON):
        with open(DASHBOARD_JSON,"r") as f:
            all_data = json.load(f)
    else:
        all_data = []

    # Update or add user
    existing = next((u for u in all_data if str(u['User_ID'])==str(user_id)), None)
    if existing:
        existing['Actual_Spending'] = actual_categories
        existing['Suggested_Spending'] = suggested
        existing['Cluster'] = cluster
    else:
        all_data.append({
            'User_ID': user_id,
            'Cluster': cluster,
            'Predicted_Savings_Rate': 0,
            'Predicted_Investment': 0,
            'Actual_Spending': actual_categories,
            'Suggested_Spending': suggested
        })

    with open(DASHBOARD_JSON,"w") as f:
        json.dump(all_data,f, indent=4)
