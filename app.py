import csv
import io
import os

import anthropic
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5MB upload limit

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = (
    "You are an expert SEO content writer. When given a search query, write a clear, "
    "authoritative answer of 1-2 paragraphs (100-200 words) that directly answers the question. "
    "Write in a helpful, natural tone suitable for a Q&A webpage. "
    "Do not include headings, bullet points, or markdown — only plain prose paragraphs. "
    "Optimise the answer to rank well for the query by naturally including the key terms."
)


def generate_answer(query: str) -> str:
    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": f"Search query: {query}"}
        ],
    )
    return message.content[0].text.strip()


def parse_gsc_csv(file_content: str) -> list[dict]:
    """
    Parse a Google Search Console query export CSV.
    Expected columns (in any order): Query, Clicks, Impressions, CTR, Position
    Falls back gracefully if only a 'Query' column is present.
    """
    reader = csv.DictReader(io.StringIO(file_content))
    rows = []
    for row in reader:
        # GSC exports use 'Top queries' or 'Query' as the column header
        query = row.get("Top queries") or row.get("Query") or row.get("query") or ""
        query = query.strip()
        if not query:
            continue
        rows.append(
            {
                "query": query,
                "clicks": row.get("Clicks", row.get("clicks", "")),
                "impressions": row.get("Impressions", row.get("impressions", "")),
                "ctr": row.get("CTR", row.get("ctr", "")),
                "position": row.get("Position", row.get("position", "")),
            }
        )
    return rows


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(force=True)
    query = (data.get("query") or "").strip()
    if not query:
        return jsonify({"error": "No query provided."}), 400
    try:
        answer = generate_answer(query)
        return jsonify({"query": query, "answer": answer})
    except anthropic.AuthenticationError:
        return jsonify({"error": "Invalid API key. Check your ANTHROPIC_API_KEY."}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/upload", methods=["POST"])
def api_upload():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded."}), 400
    f = request.files["file"]
    if not f.filename.endswith(".csv"):
        return jsonify({"error": "Please upload a .csv file."}), 400
    try:
        content = f.read().decode("utf-8-sig")  # utf-8-sig strips Excel BOM
        rows = parse_gsc_csv(content)
        if not rows:
            return jsonify({"error": "No queries found. Check the CSV format."}), 400
        return jsonify({"queries": rows})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
