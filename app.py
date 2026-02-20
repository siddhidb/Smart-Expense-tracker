import os
import pandas as pd
import json
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
from extensions import db, migrate
from models import User
# Defer heavy ML imports until needed (inside upload handler) to avoid import-time errors
from models import Document
import filetype
from file_utils import extract_text_from_image, extract_text_from_pdf, TESSERACT_AVAILABLE

# ---------------- CREATE FLASK APP ----------------
def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'database/documents.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    upload_folder = os.path.abspath('uploads')
    app.config['UPLOAD_FOLDER'] = upload_folder
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

    os.makedirs(upload_folder, exist_ok=True)
    db.init_app(app)
    migrate.init_app(app, db)
    return app

app = create_app()
login_manager = LoginManager(app)
login_manager.login_view = "login"
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'gif','doc','docx','xls','xlsx','txt'}
DASHBOARD_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard_data.json")

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ---------------- Helpers ----------------
def compute_user_insights(user_id: int) -> str:
    """Summarize dynamic data for the user: categories, top spend, suggestions, recent docs, extracted text.
    Returns a compact string suitable for LLM context.
    """
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(user_id))
    os.makedirs(user_folder, exist_ok=True)

    # 1) Collect classified CSVs and compute category sums
    categories = [
        "Food","Transportation","Grocery","Shopping","Bills","Tourism","Income",
        "Entertainment","Health","Rent","Education","Gifts","Investment","Personal Care",
        "Telecom","Utilities","Savings","Other"
    ]
    merged_df = pd.DataFrame()
    if os.path.exists(user_folder):
        for name in os.listdir(user_folder):
            if not name.endswith("_classified.csv"):
                continue
            fpath = os.path.join(user_folder, name)
            try:
                df = pd.read_csv(fpath)
                if "Predicted_Category" in df.columns and "Amount" in df.columns:
                    df["Amount"] = pd.to_numeric(df["Amount"], errors='coerce').fillna(0.0)
                    df["Predicted_Category"] = df["Predicted_Category"].astype(str).str.strip()
                    merged_df = pd.concat([merged_df, df], ignore_index=True)
            except Exception:
                continue

    cat_sums = {}
    if not merged_df.empty:
        series = merged_df.groupby("Predicted_Category")["Amount"].sum()
        for cat, val in series.items():
            try:
                cat_sums[cat] = float(val)
            except Exception:
                pass

    # 2) Top spend category
    top_category = None
    top_amount = 0.0
    if cat_sums:
        top_category, top_amount = max(cat_sums.items(), key=lambda kv: kv[1])

    # 3) Suggested Spending from dashboard JSON
    suggested_spending = {}
    if os.path.exists(DASHBOARD_JSON):
        try:
            with open(DASHBOARD_JSON, 'r') as f:
                all_users = json.load(f)
            entries = [u for u in all_users if str(u.get("User_ID")) == str(user_id)]
            merged = {}
            for e in entries:
                s = e.get("Suggested_Spending", {})
                for k, v in s.items():
                    try:
                        merged[k] = merged.get(k, 0.0) + float(v)
                    except Exception:
                        pass
            suggested_spending = merged
        except Exception:
            suggested_spending = {}

    # 4) Recent docs
    recent_docs = []
    if os.path.exists(user_folder):
        files = []
        for fn in os.listdir(user_folder):
            if fn.startswith('.') or fn.endswith('_classified.csv') or fn.endswith('_transactions.csv'):
                continue
            p = os.path.join(user_folder, fn)
            if os.path.isfile(p):
                files.append((fn, os.path.getctime(p)))
        recent_docs = [fn for fn, _ in sorted(files, key=lambda x: x[1], reverse=True)[:5]]

    # 5) Extracted text snippets from DB
    snippets = []
    try:
        docs = Document.query.filter_by(user_id=user_id).all()
        for d in docs[:5]:
            if d.extracted_text:
                snippet = d.extracted_text.strip().replace('\n', ' ')
                if len(snippet) > 400:
                    snippet = snippet[:400] + '…'
                name = getattr(d, 'original_filename', None) or getattr(d, 'filename', None) or str(d.id)
                snippets.append(f"{name}: {snippet}")
    except Exception:
        pass

    # Build context string
    parts = []
    parts.append(f"Total recent documents: {len(recent_docs)}; Recent files: {', '.join(recent_docs) if recent_docs else 'None'}")
    if cat_sums:
        cat_str = ", ".join(f"{k}={v:.2f}" for k, v in sorted(cat_sums.items(), key=lambda kv: kv[0]))
        parts.append(f"Category spending totals: {cat_str}")
    if top_category:
        parts.append(f"Highest spending category: {top_category} = {top_amount:.2f}")
    if suggested_spending:
        sug_str = ", ".join(f"{k}={float(v):.2f}" for k, v in sorted(suggested_spending.items(), key=lambda kv: kv[0]))
        parts.append(f"Suggested spending plan: {sug_str}")
    if snippets:
        parts.append("Extracted text samples: " + " | ".join(snippets))
    return "\n".join(parts)


def save_user_suggestion(user_id, document_basename, suggested_spending, actual_spending=None, cluster="Unknown", predicted_savings_rate=0.0, predicted_investment=0.0):
    data = []
    if os.path.exists(DASHBOARD_JSON):
        try:
            with open(DASHBOARD_JSON, "r") as f:
                data = json.load(f)
        except Exception:
            data = []

    entry_idx = next((i for i, u in enumerate(data) if str(u.get("User_ID")) == str(user_id) and u.get("Document") == document_basename), None)
    new_entry = {
        "User_ID": int(user_id),
        "Document": document_basename,
        "Cluster": cluster,
        "Predicted_Savings_Rate": float(predicted_savings_rate),
        "Predicted_Investment": float(predicted_investment),
        "Actual_Spending": actual_spending or {},
        "Suggested_Spending": suggested_spending
    }
    if entry_idx is not None:
        data[entry_idx] = new_entry
    else:
        data.append(new_entry)

    with open(DASHBOARD_JSON, "w") as f:
        json.dump(data, f, indent=4)

def remove_user_suggestions_for_user(user_id):
    if not os.path.exists(DASHBOARD_JSON):
        return
    try:
        with open(DASHBOARD_JSON, "r") as f:
            data = json.load(f)
    except Exception:
        data = []
    data = [u for u in data if str(u.get("User_ID")) != str(user_id)]
    with open(DASHBOARD_JSON, "w") as f:
        json.dump(data, f, indent=4)

def remove_user_suggestion_for_document(user_id, document_basename):
    if not os.path.exists(DASHBOARD_JSON):
        return
    try:
        with open(DASHBOARD_JSON, "r") as f:
            data = json.load(f)
    except Exception:
        data = []
    data = [u for u in data if not (str(u.get("User_ID")) == str(user_id) and u.get("Document") == document_basename)]
    with open(DASHBOARD_JSON, "w") as f:
        json.dump(data, f, indent=4)

def generate_simple_suggestion_from_classified(classified_csv_path, monthly_income_estimate=None):
    categories = ['Shopping','Transportation','Rent','Food','Travel','Savings','Investment','Education','Grocery','Personal Care','Entertainment']
    BUDGET_RULES = {'needs':0.5,'wants':0.3,'savings_investments':0.2}
    actual_spending = {}
    monthly_income = monthly_income_estimate or 0

    if classified_csv_path and os.path.exists(classified_csv_path):
        try:
            df = pd.read_csv(classified_csv_path)
            if "Amount" in df.columns and "Predicted_Category" in df.columns:
                actual_spending = df.groupby("Predicted_Category")["Amount"].sum().to_dict()
                total = sum(actual_spending.values())
                if monthly_income == 0:
                    monthly_income = total * 2 if total > 0 else 50000
        except Exception:
            actual_spending = {}
            if monthly_income == 0:
                monthly_income = 50000
    else:
        monthly_income = monthly_income or 50000
        actual_spending = {}

    needs = BUDGET_RULES['needs'] * monthly_income
    wants = BUDGET_RULES['wants'] * monthly_income
    savings_invest = BUDGET_RULES['savings_investments'] * monthly_income

    suggested = {
        'Shopping': wants * 0.33,
        'Transportation': needs * 0.15,
        'Rent': needs * 0.25,
        'Food': needs * 0.20,
        'Travel': wants * 0.33,
        'Savings': savings_invest * 0.5,
        'Investment': savings_invest * 0.5,
        'Education': needs * 0.15,
        'Grocery': needs * 0.15,
        'Personal Care': needs * 0.10,
        'Entertainment': wants * 0.34
    }
    return suggested, actual_spending, monthly_income

# ---------------- ROUTES ----------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route('/chat', methods=['GET'])
@login_required
def chat_page():
    return render_template('chat.html')


@app.route('/api/chat', methods=['POST'])
@login_required
def chat_api():
    data = request.get_json(silent=True) or {}
    question = data.get('question', '')
    history = data.get('history', [])
    if not question:
        return jsonify({"error": "question required"}), 400
    try:
        # Inject live user data for context
        live_data = compute_user_insights(current_user.id)
        augmented_question = f"[User Dashboard Data]\n{live_data}\n\n[User Question]\n{question}"
        
        from chatbot import answer_question
        result = answer_question(augmented_question, history)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/document/<document_id>')
@login_required
def view_document(document_id):
    # Render the document page by id
    doc = Document.query.filter_by(id=document_id, user_id=current_user.id).first()
    if not doc:
        flash('Document not found','danger')
        return redirect(url_for('dashboard'))
    # Attach a few convenience fields expected by template
    # original_filename used in templates is doc.filename or original_filename field; fallback
    return render_template('view_document.html', document=doc, now=datetime.utcnow())


@app.route('/document/content/<document_id>')
@login_required
def view_document_content(document_id):
    # Serve the raw file content for preview (iframe/img)
    doc = Document.query.filter_by(id=document_id, user_id=current_user.id).first()
    if not doc:
        flash('Document not found','danger')
        return redirect(url_for('dashboard'))
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
    file_path = os.path.join(user_folder, doc.original_filename)
    if not os.path.exists(file_path):
        flash('File missing from storage','danger')
        return redirect(url_for('dashboard'))
    # Return file for inline viewing
    try:
        return send_file(file_path)
    except Exception as e:
        print('Error sending file for preview:', e)
        flash('Could not preview file','danger')
        return redirect(url_for('dashboard'))

@app.route("/dashboard")
@login_required
def dashboard():
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
    os.makedirs(user_folder, exist_ok=True)

    # ---------------- FILE LIST ----------------
    file_list = []
    ignored_files = ['transactions.csv', 'classified_transactions.csv', 'file_metadata.json']

    # Load metadata
    metadata_path = os.path.join(user_folder, "file_metadata.json")
    metadata = {}
    if os.path.exists(metadata_path):
        try:
            with open(metadata_path, "r") as f:
                metadata = json.load(f)
        except Exception as e:
            print("Error loading file metadata:", e)
            metadata = {}

    if os.path.exists(user_folder):
        for filename in os.listdir(user_folder):
            if filename.startswith('.') or filename in ignored_files or filename.endswith('_classified.csv') or filename.endswith('_transactions.csv'):
                continue
            file_path = os.path.join(user_folder, filename)
            if os.path.isfile(file_path):
                file_meta = metadata.get(filename, {})
                file_list.append({
                    'filename': filename,
                    'original_filename': filename,
                    'file_type': filename.rsplit('.', 1)[-1].lower(),
                    'created_at': datetime.fromtimestamp(os.path.getctime(file_path)),
                    'category': file_meta.get('category', 'other'),
                    'document_type': file_meta.get('document_type', 'general')
                })

    total_docs = len(file_list)
    storage_used_mb = round(sum(os.path.getsize(os.path.join(user_folder, f['filename'])) for f in file_list) / (1024*1024), 2)
    recent_uploads = sum(1 for f in file_list if f['created_at'] >= datetime.now() - timedelta(days=7))
    expiring_soon = 0  # placeholder if you implement expiry

    # ---------------- Categories ----------------
    categories = ["Food","Transportation","Grocery","Shopping","Bills","Tourism","Income",
                  "Entertainment","Health","Rent","Education","Gifts","Investment","Personal Care",
                  "Telecom","Utilities","Savings","Other"]
    category_counts = [0]*len(categories)

    # ---------------- Merge all classified CSVs ----------------
    merged_df = pd.DataFrame()
    for f in file_list:
        base, _ = os.path.splitext(f['filename'])
        cls_csv = os.path.join(user_folder, f"{base}_classified.csv")
        if os.path.exists(cls_csv) and os.path.getsize(cls_csv) > 0:
            try:
                df = pd.read_csv(cls_csv)
                if "Predicted_Category" in df.columns and "Amount" in df.columns:
                    df["Predicted_Category"] = df["Predicted_Category"].astype(str).str.strip()
                    merged_df = pd.concat([merged_df, df], ignore_index=True)
            except Exception as e:
                print(f"Error reading {cls_csv}:", e)

    if not merged_df.empty:
        category_counts_series = merged_df.groupby("Predicted_Category")["Amount"].sum().reindex(categories, fill_value=0)
        category_counts = [float(x) for x in category_counts_series.values]

    # ---------------- Suggested Spending ----------------
    suggested_spending = {}
    if os.path.exists(DASHBOARD_JSON):
        try:
            with open(DASHBOARD_JSON, "r") as f:
                all_users_data = json.load(f)
            # Merge suggested spending across all user documents
            user_entries = [u for u in all_users_data if str(u.get("User_ID")) == str(current_user.id)]
            merged_suggestions = {}
            for entry in user_entries:
                s = entry.get("Suggested_Spending", {})
                for k, v in s.items():
                    merged_suggestions[k] = merged_suggestions.get(k, 0) + float(v)
            suggested_spending = merged_suggestions
        except Exception as e:
            print("Error loading dashboard_data.json:", e)
            suggested_spending = {}

    # ---------------- Recent Documents ----------------
    recent_documents = sorted(file_list, key=lambda x: x['created_at'], reverse=True)[:5]
    has_documents = len(recent_documents) > 0

    return render_template(
        "dashboard.html",
        documents=recent_documents,
        total_documents=total_docs,
        storage_used=storage_used_mb,
        recent_uploads=recent_uploads,
        expiring_soon=expiring_soon,
        category_labels=categories,
        category_counts=category_counts,
        suggested_spending=suggested_spending,
        has_documents=has_documents
    )


@app.route("/delete/<filename>", methods=["POST"])
@login_required
def delete_file(filename):
    filename = secure_filename(filename)
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
    file_path = os.path.join(user_folder, filename)

    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            flash(f"File '{filename}' deleted successfully","success")
        except Exception as e:
            flash(f"Error deleting '{filename}': {e}","danger")
    else:
        flash(f"File '{filename}' not found","danger")

    base, _ = os.path.splitext(filename)
    for p in [os.path.join(user_folder, f"{base}_transactions.csv"), os.path.join(user_folder, f"{base}_classified.csv")]:
        if os.path.exists(p):
            os.remove(p)

    remove_user_suggestion_for_document(current_user.id, base)

    remaining_files = [f for f in os.listdir(user_folder)
                       if os.path.isfile(os.path.join(user_folder, f)) and not f.startswith('.') and not f.endswith('_classified.csv') and not f.endswith('_transactions.csv')]
    if not remaining_files:
        remove_user_suggestions_for_user(current_user.id)

    return redirect(url_for("dashboard"))

@app.route("/download/<filename>")
@login_required
def download_file(filename):
    filename = secure_filename(filename)
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
    file_path = os.path.join(user_folder, filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    flash(f"File '{filename}' not found","danger")
    return redirect(url_for("dashboard"))


@app.route('/extract/<filename>', methods=['POST'])
@login_required
def extract_text(filename):
    """Run OCR on the given user's file, save extracted text to the Document record and redirect back to view."""
    filename = secure_filename(filename)
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
    file_path = os.path.join(user_folder, filename)

    if not os.path.exists(file_path):
        flash(f"File '{filename}' not found","danger")
        return redirect(url_for('dashboard'))

    if not TESSERACT_AVAILABLE:
        flash('Tesseract not configured. OCR not available.','warning')
        return redirect(url_for('view_document', document_id=None))

    # Try to extract text based on file type
    text = ''
    try:
        kind = filetype.guess(file_path)
        if kind is None:
            # Fallback to extension
            ext = filename.rsplit('.',1)[-1].lower()
            if ext in ['pdf']:
                text = extract_text_from_pdf(file_path)
            elif ext in ['jpg','jpeg','png','gif']:
                text = extract_text_from_image(file_path)
        else:
            if kind.mime.startswith('image/'):
                text = extract_text_from_image(file_path)
            elif kind.mime == 'application/pdf':
                text = extract_text_from_pdf(file_path)
            else:
                text = ''
    except Exception as e:
        print('Error during extraction:', e)
        text = ''

    # Save to DB Document record if exists
    base, _ = os.path.splitext(filename)
    # Try to find a Document by filename and current user
    doc = Document.query.filter_by(original_filename=filename, user_id=current_user.id).first()
    if doc:
        try:
            doc.extracted_text = text
            db.session.commit()
            flash('Extraction completed and saved.','success')
        except Exception as e:
            print('Error saving extracted text to DB:', e)
            db.session.rollback()
            flash('Extraction completed but failed to save to database.','warning')
        return redirect(url_for('view_document', document_id=doc.id))

    # If no Document record, just save extracted text to a temp file and flash
    if text:
        temp_path = os.path.join(user_folder, f"{base}_extracted.txt")
        try:
            with open(temp_path, 'w', encoding='utf-8') as f:
                f.write(text)
            flash('Extraction completed. Text saved to user folder.','success')
        except Exception as e:
            print('Error saving extracted text file:', e)
            flash('Extraction completed but failed to save text file.','warning')
    else:
        flash('No text extracted from the file.','info')

    return redirect(url_for('dashboard'))


@app.route('/api/extract/<path:filename>', methods=['POST'])
@login_required
def api_extract_text(filename):
    """API endpoint to extract OCR text and return JSON result."""
    filename = secure_filename(filename)
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
    file_path = os.path.join(user_folder, filename)

    if not os.path.exists(file_path):
        return { 'success': False, 'error': 'File not found' }, 404

    if not TESSERACT_AVAILABLE:
        return { 'success': False, 'error': 'Tesseract not configured on server' }, 400

    text = ''
    try:
        kind = filetype.guess(file_path)
        if kind is None:
            ext = filename.rsplit('.',1)[-1].lower()
            if ext == 'pdf':
                # Prefer ocr_final.extract_text for PDF if available
                try:
                    from ocr_final import extract_text as ocr_extract_text
                    text = ocr_extract_text(file_path)
                except Exception:
                    text = extract_text_from_pdf(file_path)
            else:
                text = extract_text_from_image(file_path)
        else:
            if kind.mime.startswith('image/'):
                text = extract_text_from_image(file_path)
            elif kind.mime == 'application/pdf':
                try:
                    from ocr_final import extract_text as ocr_extract_text
                    text = ocr_extract_text(file_path)
                except Exception:
                    text = extract_text_from_pdf(file_path)
            else:
                text = ''
    except Exception as e:
        print('API extraction error:', e)
        return { 'success': False, 'error': 'Extraction error' }, 500

    # Save to DB if document exists
    doc = Document.query.filter_by(original_filename=filename, user_id=current_user.id).first()
    if doc:
        try:
            doc.extracted_text = text
            db.session.commit()
        except Exception:
            db.session.rollback()

    return { 'success': True, 'text': text }


@app.route('/extracted/<path:filename>')
@login_required
def extracted_page(filename):
    """Render a separate page showing raw extracted text and parsed transactions for the given file."""
    filename = secure_filename(filename)
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
    file_path = os.path.join(user_folder, filename)

    if not os.path.exists(file_path):
        flash('File not found','danger')
        return redirect(url_for('dashboard'))

    # Prefer ocr_final.extract_text for PDF parsing
    extracted_text = ''
    try:
        kind = filetype.guess(file_path)
        if kind and kind.mime == 'application/pdf':
            try:
                from ocr_final import extract_text, parse_text_to_transactions
                extracted_text = extract_text(file_path)
                transactions_df = parse_text_to_transactions(extracted_text, user_id=str(current_user.id))
            except Exception:
                # fallback to file_utils
                extracted_text = extract_text_from_pdf(file_path)
                from ocr_final import parse_text_to_transactions
                transactions_df = parse_text_to_transactions(extracted_text, user_id=str(current_user.id))
        elif kind and kind.mime.startswith('image/'):
            extracted_text = extract_text_from_image(file_path)
            from ocr_final import parse_text_to_transactions
            transactions_df = parse_text_to_transactions(extracted_text, user_id=str(current_user.id))
        else:
            extracted_text = ''
            transactions_df = None
    except Exception as e:
        print('Error extracting on page view:', e)
        extracted_text = ''
        transactions_df = None

    # Save extracted text to DB if doc exists
    doc = Document.query.filter_by(original_filename=filename, user_id=current_user.id).first()
    if doc and extracted_text:
        try:
            doc.extracted_text = extracted_text
            db.session.commit()
        except Exception:
            db.session.rollback()

    transactions = []
    if transactions_df is not None and not transactions_df.empty:
        transactions = transactions_df.to_dict(orient='records')

    return render_template('extracted_text.html', filename=filename, extracted_text=extracted_text, transactions=transactions)

# ---------------- AUTH ----------------
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm = request.form.get("confirm_password")
        terms = request.form.get("terms")

        if password != confirm:
            flash("Passwords do not match","danger"); return redirect(url_for("register"))
        if not terms:
            flash("Accept terms","danger"); return redirect(url_for("register"))
        if User.query.filter_by(username=username).first():
            flash("Username exists","danger"); return redirect(url_for("register"))
        if User.query.filter_by(email=email).first():
            flash("Email exists","danger"); return redirect(url_for("register"))

        user = User(username=username,email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Registered successfully!","success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash("Logged in!","success")
            return redirect(url_for("dashboard"))
        flash("Invalid credentials","danger")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out","success")
    return redirect(url_for("login"))

# ---------------- FILE UPLOAD ----------------
@app.route("/upload", methods=["GET","POST"])
@login_required
def upload_file():
    if request.method == "POST":
        if 'file' not in request.files:
            flash("No file part in request","danger"); return redirect(request.url)
        files = request.files.getlist('file')
        if not files or all(f.filename == '' for f in files):
            flash("No files selected","danger"); return redirect(request.url)

        user_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
        os.makedirs(user_folder, exist_ok=True)

        # Load existing metadata
        metadata_path = os.path.join(user_folder, "file_metadata.json")
        metadata = {}
        if os.path.exists(metadata_path):
            try:
                with open(metadata_path, "r") as f:
                    metadata = json.load(f)
            except Exception:
                metadata = {}

        # Import ML helpers lazily here to avoid importing sklearn at startup
        try:
            from ocr_final import run_ocr
        except Exception:
            run_ocr = None
        try:
            from predict_demo import classify_transactions
        except Exception:
            classify_transactions = None

        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file_path = os.path.join(user_folder, filename)
                file.save(file_path)

                # Save metadata
                metadata[filename] = {
                    "category": request.form.get("category", "other"),
                    "document_type": request.form.get("document_type", "general")
                }

                # ---------- Step 1: OCR ----------
                df_transactions = pd.DataFrame(columns=["Transaction_ID","User_ID","Merchant/Source","Amount","Date/Timestamp","Type"])
                if run_ocr:
                    try:
                        df_transactions, _ = run_ocr(file_path, user_id=str(current_user.id), user_folder=user_folder)
                    except Exception as e:
                        print("OCR error:", e)

                base, _ = os.path.splitext(filename)
                tx_csv_path = os.path.join(user_folder, f"{base}_transactions.csv")
                try:
                    df_transactions.to_csv(tx_csv_path, index=False)
                except Exception as e:
                    print("Error saving transactions CSV:", e)

                # ---------- Step 2: Classification ----------
                cls_csv_path = os.path.join(user_folder, f"{base}_classified.csv")
                try:
                    if classify_transactions:
                        classify_transactions(tx_csv_path, output_csv_path=cls_csv_path)
                    else:
                        raise RuntimeError('Classifier not available')
                except Exception as e:
                    print("Classification error:", e)
                    pd.DataFrame(columns=["Transaction_ID","User_ID","Merchant/Source","Amount","Date/Timestamp","Predicted_Category"]).to_csv(cls_csv_path, index=False)

                # ---------- Step 3: Suggestion ----------
                suggested, actual_spending, monthly_income = generate_simple_suggestion_from_classified(cls_csv_path)
                save_user_suggestion(current_user.id, base, suggested, actual_spending, cluster="Saver" if monthly_income>50000 else "Spender")

            else:
                flash(f"File type not allowed: {file.filename}","danger")
                return redirect(request.url)

        # Save metadata to JSON
        try:
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=4)
        except Exception as e:
            print("Error saving file metadata:", e)

        flash("File(s) uploaded successfully!","success")
        return redirect(url_for("dashboard"))

    return render_template("upload.html")


if __name__=="__main__":
    app.run(debug=True)
