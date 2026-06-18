from flask import Flask, request, jsonify, send_from_directory
import pandas as pd
import os

app = Flask(__name__, static_folder='static', static_url_path='')

EXCEL_PATH = os.path.join(os.path.dirname(__file__), 'test.xlsx')

def load_data():
    if not os.path.exists(EXCEL_PATH):
        return pd.DataFrame()
    try:
        # Load Excel file (always reload to keep it "well connected")
        df = pd.read_excel(EXCEL_PATH)
        df = df.fillna("")
        return df
    except Exception as e:
        print(f"Error loading Excel: {e}")
        return pd.DataFrame()

def parse_age_match(excel_age_str, user_age):
    excel_age_str = str(excel_age_str).strip()
    if not excel_age_str:
        return True
    try:
        if '-' in excel_age_str:
            parts = excel_age_str.split('-')
            low = int(parts[0].strip())
            high = int(parts[1].strip())
            return low <= user_age <= high
        elif excel_age_str.endswith('+'):
            low = int(excel_age_str[:-1].strip())
            return user_age >= low
        else:
            return user_age == int(excel_age_str)
    except ValueError:
        return True # Default to True if we cannot parse it

def clean_topic(topic):
    topic = str(topic).strip()
    topic_lower = topic.lower()
    if 'ocd/bipolar' in topic_lower:
        return 'OCD/Bipolar'
    if 'teenage struggles' in topic_lower or 'tennage struggles' in topic_lower:
        return 'Teenage Struggles'
    return topic

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/filters', methods=['GET'])
def get_filters():
    df = load_data()
    if df.empty:
        return jsonify({
            "topics": [],
            "branches": ["Panthapath", "Banani", "Uttara", "Online"],
            "religions": ["No Preference", "Muslim", "Hindu", "Christian", "Buddhist"]
        })
    
    # Extract topics and clean them
    raw_topics = df['Topic'].unique()
    cleaned_topics = sorted(list(set(clean_topic(t) for t in raw_topics if str(t).strip())))
    
    # Remove "Unknown" or empty topics if any, to keep UI clean, but keep them if they are common
    if "Unknown" in cleaned_topics:
        cleaned_topics.remove("Unknown")
        cleaned_topics.append("Unknown")
        
    branches = ["Panthapath", "Banani", "Uttara", "Online"]
    religions = ["No Preference", "Muslim", "Hindu", "Christian", "Buddhist"]
    
    return jsonify({
        "topics": cleaned_topics,
        "branches": branches,
        "religions": religions
    })

@app.route('/api/suggest', methods=['POST'])
def suggest_doctors():
    data = request.json or {}
    user_topic = data.get('topic', '').strip()
    user_branch = data.get('branch', '').strip()
    user_age_str = data.get('age', '')
    user_religion = data.get('religion', 'No Preference').strip()
    
    df = load_data()
    if df.empty:
        return jsonify({"results": [], "error": "Excel database not found."})
        
    filtered_df = df.copy()
    
    # 1. Filter by Topic (supporting cleaned topics)
    if user_topic:
        def topic_matches(row_topic):
            cleaned_row_topic = clean_topic(row_topic)
            return cleaned_row_topic.lower() == user_topic.lower()
        
        filtered_df = filtered_df[filtered_df['Topic'].apply(topic_matches)]
        
    # 2. Filter by Branch
    if user_branch:
        def branch_matches(row_branch):
            rb = str(row_branch).lower().strip()
            ub = user_branch.lower().strip()
            if ub == 'online':
                return 'online' in rb
            return ub == rb
            
        filtered_df = filtered_df[filtered_df['Branch'].apply(branch_matches)]
        
    # 3. Filter by Age
    if user_age_str != '':
        filtered_df = filtered_df[filtered_df['Age of the Patient'].astype(str).str.strip() == user_age_str.strip()]
            
    # 4. Filter by Religious Preference
    if user_religion:
        col_name = 'Religious Preference'
        if col_name in filtered_df.columns:
            if user_religion.lower() == 'islamic':
                filtered_df = filtered_df[filtered_df[col_name].astype(str).str.lower() == 'muslim']
            elif user_religion.lower() == 'general':
                filtered_df = filtered_df[filtered_df[col_name].astype(str).str.lower() != 'muslim']
            
    # Format and return results
    results = []
    for _, row in filtered_df.iterrows():
        results.append({
            "name": row.get("Name", ""),
            "profession": row.get("Profession", ""),
            "topic": clean_topic(row.get("Topic", "")),
            "branch": row.get("Branch", ""),
            "duration": str(row.get("Duration (Min)", "")),
            "fee": str(row.get("Fee (BDT)", "")),
            "religion": row.get("Religious Preference", "No Preference")
        })
        
    return jsonify({"results": results})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
