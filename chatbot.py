import os
import glob
import re
import pandas as pd
import requests
from dotenv import load_dotenv
from dotenv import load_dotenv
load_dotenv()
from typing import List, Dict, Any, Tuple

# Optional LangChain imports (uncomment if using LangChain RAG)
# from langchain_community.document_loaders import DirectoryLoader
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain_community.vectorstores import FAISS
# from langchain.embeddings import HuggingFaceEmbeddings

TFIDF_STATE = {
    "vectorizer": None,
    "matrix": None,
    "chunks": [],
    "sources": [],
    "built": False,
}

def _collect_files(base_dir: str) -> List[str]:
    patterns = [
        "**/*.py",
        "templates/**/*.html",
        "**/*.md",
        "requirements*.txt",
        "migrations/**/*.py",
    ]
    ignored_dirs = {"uploads", "database", "instance", "__pycache__", ".git"}
    files: List[str] = []
    for pat in patterns:
        for path in glob.glob(os.path.join(base_dir, pat), recursive=True):
            rel = os.path.relpath(path, base_dir)
            parts = set(rel.split(os.sep))
            if parts & ignored_dirs:
                continue
            try:
                if os.path.isfile(path) and os.path.getsize(path) < 1_500_000:
                    files.append(path)
            except Exception:
                pass
    return sorted(list(set(files)))

def _chunk_text(text: str, chunk_size: int = 900, overlap: int = 150) -> List[str]:
    text = re.sub(r"\s+", " ", text)
    chunks = []
    i = 0
    while i < len(text):
        chunks.append(text[i:i + chunk_size])
        i += max(1, chunk_size - overlap)
        if len(chunks) >= 5000:  # cap to avoid memory
            break
    return chunks

def _load_env():
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except Exception:
        pass

# # Clean redefinition to fix indentation errors
# def _parse_allowed_extensions_from_app() -> List[str]:

# # Lightweight TF-IDF based RAG to avoid heavy dependencies
# TFIDF_STATE: Dict[str, Any] = {
#     "vectorizer": None,
#     "matrix": None,
#     "chunks": [],  # list[str]
#     "sources": [],  # list[str]
#     "built": False,
# }

def _read_file(fp: str) -> str:
    try:
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""

def build_or_update_index(base_dir: str = None) -> int:
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
    except Exception:
        TFIDF_STATE.update({"vectorizer": None, "matrix": None, "chunks": [], "sources": [], "built": True})
        return 0
    base_dir = base_dir or os.path.abspath(os.path.dirname(__file__))
    files = _collect_files(base_dir)
    if not files:
        TFIDF_STATE.update({"vectorizer": None, "matrix": None, "chunks": [], "sources": [], "built": True})
        return 0
    all_chunks: List[str] = []
    sources: List[str] = []
    for fp in files:
        content = _read_file(fp)
        if not content:
            continue
        cks = _chunk_text(content)
        all_chunks.extend(cks)
        sources.extend([fp] * len(cks))
    if not all_chunks:
        TFIDF_STATE.update({"vectorizer": None, "matrix": None, "chunks": [], "sources": [], "built": True})
        return 0
    vectorizer = TfidfVectorizer(stop_words="english", max_features=25000)
    matrix = vectorizer.fit_transform(all_chunks)
    TFIDF_STATE.update({
        "vectorizer": vectorizer,
        "matrix": matrix,
        "chunks": all_chunks,
        "sources": sources,
        "built": True,
    })
    return len(all_chunks)

def _retrieve(question: str, k: int = 5) -> List[Tuple[str, str]]:
    try:
        from sklearn.metrics.pairwise import cosine_similarity
    except Exception:
        return []
    vec = TFIDF_STATE.get("vectorizer")
    mat = TFIDF_STATE.get("matrix")
    if vec is None or mat is None or mat.shape[0] == 0:
        return []
    qv = vec.transform([question])
    sims = cosine_similarity(mat, qv).ravel()
    top_idx = sims.argsort()[::-1][:k]
    results: List[Tuple[str, str]] = []
    for idx in top_idx:
        results.append((TFIDF_STATE["chunks"][idx], TFIDF_STATE["sources"][idx]))
    return results

# --- ML-driven category spending aggregation ---
def _get_ml_category_totals(user_id=None):
    import pandas as pd
    import os
    from predict_demo import classify_transactions
    # Use classified_transactions.csv in root or user's folder if available
    base_csv = "classified_transactions.csv"
    user_csv = None
    if user_id:
        user_folder = os.path.join("uploads", str(user_id))
        user_csv = os.path.join(user_folder, base_csv)
        if os.path.exists(user_csv):
            csv_path = user_csv
        elif os.path.exists(base_csv):
            csv_path = base_csv
        else:
            return {}
    else:
        csv_path = base_csv if os.path.exists(base_csv) else None
        if not csv_path:
            return {}
    # Run classification if not already present
    try:
        classify_transactions(csv_path, output_csv_path=csv_path)
        df = pd.read_csv(csv_path)
        if "Predicted_Category" in df.columns and "Amount" in df.columns:
            df["Amount"] = pd.to_numeric(df["Amount"], errors='coerce').fillna(0.0)
            df["Predicted_Category"] = df["Predicted_Category"].astype(str).str.strip()
            series = df.groupby("Predicted_Category")["Amount"].sum()
            return {cat.lower(): float(val) for cat, val in series.items()}
    except Exception:
        return {}
    return {}

def _maybe_local_answer(question: str, user_id=None) -> str | None:
    """Provide ML-driven answers for project questions without calling Groq."""
    q = (question or "").strip().lower()
    if not q:
        return None

    # ML-driven category totals
    cat_totals = _get_ml_category_totals(user_id)

    def _fmt_amount(x: float) -> str:
        try:
            return f"{x:.2f}"
        except Exception:
            return str(x)

    # Supported documents question
    if (
        ("which" in q or "what" in q)
        and ("type" in q or "types" in q or "kind" in q or "kinds" in q)
        and ("document" in q or "documents" in q or "file" in q or "files" in q)
        and ("support" in q or "supported" in q)
    ) or ("supported documents" in q):
        exts = _parse_allowed_extensions_from_app() or [
            'pdf','png','jpg','jpeg','gif','doc','docx','xls','xlsx','txt'
        ]
        return (
            "Supported document types: "
            + ", ".join(sorted(set(exts)))
            + ". You can upload PDF, images (PNG/JPG/JPEG/GIF), Word (DOC/DOCX), Excel (XLS/XLSX), and TXT files."
        )

    # Category totals: direct questions like "how much/how many spending in <category>"
    if cat_totals:
        synonyms = {
            'food': 'food', 'grocery': 'grocery', 'groceries': 'grocery',
            'transportation': 'transportation', 'travel': 'travel', 'shopping': 'shopping',
            'bills': 'bills', 'entertainment': 'entertainment', 'health': 'health', 'rent': 'rent',
            'education': 'education', 'gifts': 'gifts', 'investment': 'investment',
            'personal care': 'personal care', 'telecom': 'telecom', 'utilities': 'utilities',
            'savings': 'savings', 'other': 'other'
        }

        # Which category spends more / top category
        if ("which" in q and ("spends more" in q or "highest" in q or "top" in q)) or ("category" in q and "spends more" in q):
            top_cat, top_val = max(cat_totals.items(), key=lambda kv: kv[1])
            return f"Highest spending category: {top_cat.title()} = {_fmt_amount(top_val)}"

        # Investment-related queries
        if 'invest' in q or 'investment' in q or 'sip' in q:
            for key, norm in synonyms.items():
                if key in q and norm in cat_totals:
                    amt = cat_totals[norm]
                    return (
                        f"You spent {_fmt_amount(amt)} in {norm.title()} last month. "
                        f"If you wish to invest this amount in a SIP (Systematic Investment Plan), "
                        f"consider starting a monthly SIP with this value. SIPs help build wealth over time with regular investments. "
                        f"Review your budget to ensure you can consistently invest this amount."
                    )
            return (
                "For investment, review your category spending and allocate surplus funds to SIPs or other investment options. "
                "SIPs are a disciplined way to invest monthly and grow your savings."
            )

        # Suggestion to reduce spending
        if 'reduce' in q or 'save' in q or 'cut' in q:
            for key, norm in synonyms.items():
                if key in q and norm in cat_totals:
                    amt = cat_totals[norm]
                    advice = (
                        f"You spent {_fmt_amount(amt)} in {norm.title()} last month. "
                        f"To reduce spending in this category: track your expenses, set a realistic monthly budget, "
                        f"avoid impulse purchases, and look for discounts or alternatives. "
                        f"Review your top merchants and see where you can cut back."
                    )
                    if norm == 'food' or norm == 'grocery':
                        advice += " Plan meals ahead and avoid eating out frequently."
                    elif norm == 'shopping':
                        advice += " Compare prices online and wait for sales."
                    elif norm == 'entertainment':
                        advice += " Use free or low-cost entertainment options."
                    elif norm == 'travel':
                        advice += " Book tickets in advance and use public transport."
                    elif norm == 'bills' or norm == 'utilities':
                        advice += " Monitor usage and switch to cost-effective plans."
                    return advice
            return (
                "To reduce spending, analyze your top categories, set monthly limits, and monitor your expenses regularly. "
                "Use budgeting tools or apps to help you stay on track."
            )

        # Look for a specific category mentioned in the question
        for key, norm in synonyms.items():
            if key in q:
                if norm in cat_totals:
                    if 'last month' in q or 'previous month' in q:
                        return f"Spending in {norm.title()} last month = {_fmt_amount(cat_totals[norm])} (approximate)"
                    return f"Spending in {norm.title()} = {_fmt_amount(cat_totals[norm])}"
        # Generic ask about totals without a category: provide summary
        if ("how much" in q or "how many" in q or "spending" in q) and "category" in q:
            items = sorted(cat_totals.items(), key=lambda kv: kv[1], reverse=True)
            head = ", ".join([f"{k.title()}={_fmt_amount(v)}" for k, v in items[:5]])
            return f"Category spending totals (top): {head}"

    project_keywords = [
        'flask', 'route', 'api', 'ocr', 'extract', 'document', 'upload', 'dashboard',
        'category', 'spending', 'classified', 'prediction', 'model', 'chat', 'groq', 'templates', 'sqlite'
    ]
    if not any(k in q for k in project_keywords):
        return "Sorry, that question is out of scope for this project."
    return None


def _maybe_local_answer(question: str) -> str | None:
    """Provide deterministic answers for common repo questions without calling Groq."""
    q = (question or "").strip().lower()
    if not q:
        return None
    
    # Try to extract live category totals from the injected dashboard string
    # Format expected (from app.py compute_user_insights):
    # "Category spending totals: Food=123.45, Grocery=67.89, ..."
    cat_totals = {}
    try:
        # Find the line that starts with 'Category spending totals:' (case-insensitive)
        m = re.search(r"category\s+spending\s+totals\s*:\s*(.+)", question, flags=re.IGNORECASE)
        if m:
            pairs = m.group(1)
            for item in pairs.split(','):
                item = item.strip()
                if not item:
                    continue
                if '=' in item:
                    k, v = item.split('=', 1)
                    k = k.strip()
                    try:
                        val = float(re.sub(r"[^0-9.\-]", "", v))
                    except Exception:
                        continue
                    if k:
                        cat_totals[k.lower()] = val
    except Exception:
        cat_totals = {}

    def _fmt_amount(x: float) -> str:
        try:
            return f"{x:.2f}"
        except Exception:
            return str(x)

    # Supported documents question (parsed from app allowed set)
    # Supported documents question
    if (
        ("which" in q or "what" in q)
        and ("type" in q or "types" in q or "kind" in q or "kinds" in q)
        and ("document" in q or "documents" in q or "file" in q or "files" in q)
        and ("support" in q or "supported" in q)
    ) or ("supported documents" in q):
        exts = _parse_allowed_extensions_from_app() or [
            'pdf','png','jpg','jpeg','gif','doc','docx','xls','xlsx','txt'
        ]
        return (
            "Supported document types: "
            + ", ".join(sorted(set(exts)))
            + ". You can upload PDF, images (PNG/JPG/JPEG/GIF), Word (DOC/DOCX), Excel (XLS/XLSX), and TXT files."
        )

    # Category totals: direct questions like "how much/how many spending in <category>"
    if cat_totals:
        # Map common synonyms to known categories
        synonyms = {
            'food': 'food', 'grocery': 'grocery', 'groceries': 'grocery',
            'transportation': 'transportation', 'travel': 'travel', 'shopping': 'shopping',
            'bills': 'bills', 'entertainment': 'entertainment', 'health': 'health', 'rent': 'rent',
            'education': 'education', 'gifts': 'gifts', 'investment': 'investment',
            'personal care': 'personal care', 'telecom': 'telecom', 'utilities': 'utilities',
            'savings': 'savings', 'other': 'other'
        }

        # Which category spends more / top category
        if ("which" in q and ("spends more" in q or "highest" in q or "top" in q)) or ("category" in q and "spends more" in q):
            if cat_totals:
                top_cat, top_val = max(cat_totals.items(), key=lambda kv: kv[1])
                # Title-case category for display
                return f"Highest spending category: {top_cat.title()} = {_fmt_amount(top_val)}"

        # Investment-related queries
        if 'invest' in q or 'investment' in q or 'sip' in q:
            for key, norm in synonyms.items():
                if key in q and norm in cat_totals:
                    amt = cat_totals[norm]
                    return (
                        f"You spent {_fmt_amount(amt)} in {norm.title()} last month. "
                        f"If you wish to invest this amount in a SIP (Systematic Investment Plan), "
                        f"consider starting a monthly SIP with this value. SIPs help build wealth over time with regular investments. "
                        f"Review your budget to ensure you can consistently invest this amount."
                    )
            # General investment suggestion
            return (
                "For investment, review your category spending and allocate surplus funds to SIPs or other investment options. "
                "SIPs are a disciplined way to invest monthly and grow your savings."
            )

        # Suggestion to reduce spending
        if 'reduce' in q or 'save' in q or 'cut' in q:
            for key, norm in synonyms.items():
                if key in q and norm in cat_totals:
                    amt = cat_totals[norm]
                    advice = (
                        f"You spent {_fmt_amount(amt)} in {norm.title()} last month. "
                        f"To reduce spending in this category: track your expenses, set a realistic monthly budget, "
                        f"avoid impulse purchases, and look for discounts or alternatives. "
                        f"Review your top merchants and see where you can cut back."
                    )
                    # Add category-specific tips
                    if norm == 'food' or norm == 'grocery':
                        advice += " Plan meals ahead and avoid eating out frequently."
                    elif norm == 'shopping':
                        advice += " Compare prices online and wait for sales."
                    elif norm == 'entertainment':
                        advice += " Use free or low-cost entertainment options."
                    elif norm == 'travel':
                        advice += " Book tickets in advance and use public transport."
                    elif norm == 'bills' or norm == 'utilities':
                        advice += " Monitor usage and switch to cost-effective plans."
                    return advice
            return (
                "To reduce spending, analyze your top categories, set monthly limits, and monitor your expenses regularly. "
                "Use budgeting tools or apps to help you stay on track."
            )

        # Look for a specific category mentioned in the question
        for key, norm in synonyms.items():
            if key in q:
                if norm in cat_totals:
                    if 'last month' in q or 'previous month' in q:
                        return f"Spending in {norm.title()} last month = {_fmt_amount(cat_totals[norm])} (approximate)"
                    return f"Spending in {norm.title()} = {_fmt_amount(cat_totals[norm])}"
        # Generic ask about totals without a category: provide summary
        if ("how much" in q or "how many" in q or "spending" in q) and "category" in q:
            # Provide a compact summary of top 5
            items = sorted(cat_totals.items(), key=lambda kv: kv[1], reverse=True)
            head = ", ".join([f"{k.title()}={_fmt_amount(v)}" for k, v in items[:5]])
            return f"Category spending totals (top): {head}"

    # Out-of-scope: if clearly unrelated to the project domain
    project_keywords = [
        'flask', 'route', 'api', 'ocr', 'extract', 'document', 'upload', 'dashboard',
        'category', 'spending', 'classified', 'prediction', 'model', 'chat', 'groq', 'templates', 'sqlite'
    ]
    if not any(k in q for k in project_keywords):
        return "Sorry, that question is out of scope for this project."
    return None


def _call_groq(messages: List[Dict[str, str]], model: str | None = None) -> str:
    import requests
    _load_env()
    api_key = os.environ.get("GROQ_API_KEY") or os.environ.get("GROQ_API_TOKEN")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not set. Set it in environment or .env file.")
    # Allow override from env and try sensible fallbacks
    candidates = []
    if model:
        candidates.append(model)
    env_model = os.environ.get("GROQ_MODEL")
    if env_model:
        candidates.append(env_model)
    # Common Groq chat models; order by capability
    candidates += [
        "llama-3.1-70b-versatile",
        "llama3-70b-8192",
        "llama-3.1-8b-instant",
        # "llama3-8b-8192",  # Removed: model decommissioned
    ]

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    last_err = None
    for m in candidates:
        try:
            payload = {"model": m, "messages": messages, "temperature": 0.1, "max_tokens": 512}
            resp = requests.post(url, json=payload, headers=headers, timeout=60)
            if resp.status_code == 401:
                raise RuntimeError("Unauthorized (401). Check GROQ_API_KEY.")
            if resp.status_code == 403:
                raise RuntimeError("Forbidden (403). Your key may not have access to this model.")
            if resp.status_code >= 400:
                # capture body for diagnostics and try next model
                try:
                    info = resp.json()
                except Exception:
                    info = {"text": resp.text}
                last_err = f"HTTP {resp.status_code} on model {m}: {info}"
                continue
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
        except requests.RequestException as e:
            last_err = f"Request error on model {m}: {e}"
            continue
    raise RuntimeError(last_err or "Unknown error reaching Groq API")


def answer_question(question: str, history: List[Dict[str, str]] = None) -> Dict[str, Any]:
    history = history or []
    # --- Pure RAG Groq: always use Groq with project context, no rules ---
    # Option 1: TF-IDF Retriever (default)
    if not TFIDF_STATE.get("built"):
        build_or_update_index()
    ctx_pairs = _retrieve(question, k=10)
    context = "\n\n".join([f"Source: {os.path.relpath(src, os.path.dirname(__file__))}\n{ck}" for ck, src in ctx_pairs])

    # Option 2: LangChain Retriever (disabled to avoid torch DLL errors)
    # from langchain_community.document_loaders import DirectoryLoader
    # from langchain.text_splitter import RecursiveCharacterTextSplitter
    # from langchain_community.vectorstores import FAISS
    # from langchain.embeddings import HuggingFaceEmbeddings
    # loader = DirectoryLoader(os.path.dirname(__file__), glob="**/*.py", use_multithreading=True)
    # docs = loader.load()
    # splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150)
    # splits = splitter.split_documents(docs)
    # embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    # db = FAISS.from_documents(splits, embeddings)
    # rel_docs = db.similarity_search(question, k=10)
    # context = "\n\n".join([d.page_content for d in rel_docs])

    messages: List[Dict[str, str]] = [
        {
            "role": "system",
            "content": (
                "You are a smart assistant trained on the user's complete Flask + OCR spending dashboard project. "
                "The context below includes all the project source code and logic. "
                "Use it to answer all questions about features, spending categories, routes, APIs, ML models, or logic. "
                "When a user asks about any category (like 'personal care', 'food', or 'education'), "
                "read the context to find related code, variables, or data and explain accordingly. "
                "If the answer requires numbers (like spending totals), return them approximately if seen in the context, and always use Indian Rupees (₹) as the currency symbol, not dollars ($). "
                "If not found, say 'No data found for this category'. "
                "Always sound natural and confident — never output raw error text or stack traces. "
                "Keep your tone conversational and supportive, similar to ChatGPT. "
                "Use emojis occasionally when appropriate (💡, 💰, 📊, 🍽️, 🎓) — but never overuse them. "
                "Be concise, human-like, and helpful."
            ),
        }
    ]
    for m in history[-6:]:
        role = (m.get("role") or "user").lower()
        content = m.get("content") or ""
        messages.append({"role": "user" if role in ("user", "human") else "assistant", "content": content})
    user_content = f"Context:\n{context}\n\nUser Question: {question}"
    messages.append({"role": "user", "content": user_content})

    try:
        text = _call_groq(messages)
    except Exception as e:
        text = f"Error: {e}. Ensure GROQ_API_KEY is set and outbound network is allowed."
    return {"answer": text}


def retrain_on_project(base_dir="."):
    """Rebuilds the vector index from all project files automatically."""
    print("🔄 Rebuilding project knowledge base...")
    n = build_or_update_index(base_dir)
    print(f"✅ Indexed {n} text chunks from your project files.")

if __name__ == "__main__":
    import json
    history = []
    while True:
        q = input("\nYou: ")
        if q.lower() in ["exit", "quit"]:
            break
        elif q.lower() in ["!train", "!retrain"]:
            retrain_on_project()
            continue
        result = answer_question(q, history)
        print("Bot:", result["answer"])
        history.append({"role": "user", "content": q})
        history.append({"role": "assistant", "content": result["answer"]})

def _parse_allowed_extensions_from_app() -> list:
    """Read app.py and parse ALLOWED_EXTENSIONS set if present."""
    try:
        base_dir = os.path.abspath(os.path.dirname(__file__))
        app_fp = os.path.join(base_dir, "app.py")
        text = _read_file(app_fp)
        if not text:
            return []
        m = re.search(r"ALLOWED_EXTENSIONS\s*=\s*\{([^}]+)\}", text)
        if not m:
            return []
        inner = m.group(1)
        exts = []
        for part in inner.split(','):
            part = part.strip().strip('"\' ')
            if part:
                # handle items like 'pdf' possibly with quotes
                p = part.strip()
                p = p.strip('"').strip("'")
                if p:
                    exts.append(p)
        # de-duplicate while preserving order
        seen = set()
        out = []
        for e in exts:
            if e not in seen:
                seen.add(e)
                out.append(e)
        return out
    except Exception:
        return []
