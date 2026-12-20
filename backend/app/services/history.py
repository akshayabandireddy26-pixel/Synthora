import json
import sqlite3
import uuid
import re
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parents[2] / "synthora_history.db"


def now():
    return datetime.now(timezone.utc).isoformat()


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def validate_device_id(device_id):
    try:
        return str(uuid.UUID(device_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("A valid anonymous device ID is required.")



TOPIC_GROUPS = {
    "Sports and Cricket": [
        "cricket", "kohli", "dhoni", "rohit sharma", "virat",
        "ipl", "bcci", "icc", "batsman", "bowler", "wicket",
        "batting", "bowling", "football", "soccer", "tennis",
        "player", "sports", "match", "tournament", "world cup"
    ],
    "Artificial Intelligence": [
        "ai", "artificial intelligence", "machine learning", "deep learning",
        "llm", "large language model", "agent", "agents", "rag",
        "neural network", "generative ai", "chatbot", "transformer"
    ],
    "Electric Vehicle Technology": [
        "electric vehicle", "ev", "battery", "charging", "charger",
        "range", "solid state", "motor", "automotive"
    ],
    "Education and Learning": [
        "education", "school", "college", "university", "student",
        "teaching", "learning", "curriculum", "admission", "exam"
    ],
    "Healthcare and Medical Research": [
        "cancer", "medical", "health", "drug", "treatment", "clinical",
        "disease", "medicine", "patient", "diagnosis", "therapy"
    ],
    "Business and Finance": [
        "business", "finance", "investment", "bank", "loan", "market",
        "revenue", "startup", "company", "economy", "stock"
    ],
    "Software and Technology": [
        "software", "programming", "python", "javascript", "react",
        "database", "api", "frontend", "backend", "cloud", "cybersecurity"
    ],
    "Agriculture and Food": [
        "agriculture", "farming", "crop", "paddy", "rice", "food",
        "soil", "farmer", "irrigation", "processing"
    ],
    "Energy and Sustainability": [
        "energy", "solar", "wind", "renewable", "power", "electricity",
        "sustainability", "climate", "carbon"
    ],
}

def infer_session_title(questions):
    combined = " ".join(questions).lower()
    normalized = re.sub(r"[^a-z0-9 ]+", " ", combined)
    scores = {}

    for topic, keywords in TOPIC_GROUPS.items():
        score = 0
        for keyword in keywords:
            if " " in keyword:
                score += normalized.count(keyword) * 2
            else:
                score += len(re.findall(r"\b" + re.escape(keyword) + r"\b", normalized))
        if score:
            scores[topic] = score

    if scores:
        return max(scores, key=scores.get)

    stop_words = {
        "what", "which", "when", "where", "why", "how", "does", "can",
        "could", "should", "would", "will", "the", "and", "for", "with",
        "from", "about", "into", "this", "that", "are", "is", "was",
        "were", "have", "has", "had", "research", "explain", "find",
        "tell", "me", "please", "best", "latest"
    }
    words = re.findall(r"\b[a-z][a-z0-9]{2,}\b", normalized)
    useful = [word for word in words if word not in stop_words]
    common = [word.title() for word, _ in Counter(useful).most_common(3)]
    return " · ".join(common) if common else "General Research"


def refresh_session_title(connection, device_id, session_id):
    rows = connection.execute("""
        SELECT question FROM research_history
        WHERE device_id = ? AND session_id = ?
        ORDER BY saved_at
    """, (device_id, session_id)).fetchall()

    if not rows:
        connection.execute("""
            DELETE FROM research_sessions
            WHERE id = ? AND device_id = ?
        """, (session_id, device_id))
        return

    title = infer_session_title([row["question"] for row in rows])
    connection.execute("""
        UPDATE research_sessions
        SET title = ?
        WHERE id = ? AND device_id = ?
    """, (title, session_id, device_id))


def initialize_history_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS research_sessions (
                id TEXT PRIMARY KEY,
                device_id TEXT NOT NULL,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS research_history (
                id TEXT PRIMARY KEY,
                device_id TEXT NOT NULL,
                question TEXT NOT NULL,
                result_json TEXT NOT NULL,
                saved_at TEXT NOT NULL
            )
        """)
        columns = {
            row["name"] for row in
            connection.execute("PRAGMA table_info(research_history)").fetchall()
        }
        if "session_id" not in columns:
            connection.execute(
                "ALTER TABLE research_history ADD COLUMN session_id TEXT"
            )
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_device
            ON research_history(device_id, saved_at DESC)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_session
            ON research_history(session_id, saved_at DESC)
        """)

        # Preserve and group records created before session support.
        legacy = connection.execute("""
            SELECT DISTINCT device_id FROM research_history
            WHERE session_id IS NULL
        """).fetchall()
        for row in legacy:
            device_id = row["device_id"]
            session_id = str(uuid.uuid4())
            timestamp = now()
            connection.execute("""
                INSERT INTO research_sessions
                (id, device_id, title, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (session_id, device_id, "General Research",
                  timestamp, timestamp))
            connection.execute("""
                UPDATE research_history SET session_id = ?
                WHERE device_id = ? AND session_id IS NULL
            """, (session_id, device_id))


def create_session(device_id):
    device_id = validate_device_id(device_id)
    session_id = str(uuid.uuid4())
    timestamp = now()
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO research_sessions
            (id, device_id, title, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (session_id, device_id, "New Research", timestamp, timestamp))
    return {"id": session_id, "title": "New Research",
            "createdAt": timestamp, "updatedAt": timestamp, "researches": []}


def get_sessions(device_id):
    device_id = validate_device_id(device_id)
    with get_connection() as connection:
        sessions = connection.execute("""
            SELECT * FROM research_sessions
            WHERE device_id = ?
            ORDER BY updated_at DESC
        """, (device_id,)).fetchall()

        result = []
        for session in sessions:
            rows = connection.execute("""
                SELECT id, result_json, saved_at FROM research_history
                WHERE device_id = ? AND session_id = ?
                ORDER BY saved_at DESC
            """, (device_id, session["id"])).fetchall()
            researches = []
            for row in rows:
                item = json.loads(row["result_json"])
                item["id"] = row["id"]
                item["session_id"] = session["id"]
                item["savedAt"] = row["saved_at"]
                researches.append(item)
            result.append({
                "id": session["id"],
                "title": session["title"],
                "createdAt": session["created_at"],
                "updatedAt": session["updated_at"],
                "researches": researches
            })
    # Hide empty sessions and refresh names from all questions in each group.
    result = [session for session in result if session["researches"]]
    with get_connection() as connection:
        for session in result:
            refresh_session_title(connection, device_id, session["id"])
            session["title"] = infer_session_title(
                [item["question"] for item in session["researches"]]
            )
    return result


def save_history(device_id, result):
    device_id = validate_device_id(device_id)
    question = result.get("question", "").strip()
    session_id = result.get("session_id")

    if not question:
        raise ValueError("Research question is required.")

    with get_connection() as connection:
        session = connection.execute("""
            SELECT id FROM research_sessions
            WHERE id = ? AND device_id = ?
        """, (session_id, device_id)).fetchone() if session_id else None

        if not session:
            created = create_session(device_id)
            session_id = created["id"]

        saved_at = now()
        record_id = str(uuid.uuid4())
        stored_result = {**result, "session_id": session_id}

        connection.execute("""
            INSERT INTO research_history
            (id, device_id, question, result_json, saved_at, session_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (record_id, device_id, question, json.dumps(stored_result),
              saved_at, session_id))

        refresh_session_title(connection, device_id, session_id)
        connection.execute("""
            UPDATE research_sessions
            SET updated_at = ?
            WHERE id = ? AND device_id = ?
        """, (saved_at, session_id, device_id))

    return {**stored_result, "id": record_id, "savedAt": saved_at}


def get_history(device_id):
    return [
        item
        for session in get_sessions(device_id)
        for item in session["researches"]
    ]


def delete_history(device_id, record_id):
    device_id = validate_device_id(device_id)
    with get_connection() as connection:
        row = connection.execute("""
            SELECT session_id FROM research_history
            WHERE device_id = ? AND id = ?
        """, (device_id, record_id)).fetchone()
        cursor = connection.execute("""
            DELETE FROM research_history
            WHERE device_id = ? AND id = ?
        """, (device_id, record_id))
        if row and row["session_id"]:
            refresh_session_title(connection, device_id, row["session_id"])
    return cursor.rowcount > 0
