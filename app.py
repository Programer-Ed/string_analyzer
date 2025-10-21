from flask import Flask, request, jsonify
from datetime import datetime
import hashlib
import re

app = Flask(__name__)

storage = {}

def analyze_string(value: str):
    value_clean = value.strip()
    sha = hashlib.sha256(value_clean.encode()).hexdigest()
    freq = {ch: value_clean.count(ch) for ch in set(value_clean)}

    return {
        "length": len(value_clean),
        "is_palindrome": value_clean.lower() == value_clean[::-1].lower(),
        "unique_characters": len(set(value_clean)),
        "word_count": len(value_clean.split()),
        "sha256_hash": sha,
        "character_frequency_map": freq
    }

strings_data = {
    "hello": {"length": 5, "is_palindrome": False},
    "level": {"length": 5, "is_palindrome": True},
    "gojo": {"length": 4, "is_palindrome": False},
}

@app.route("/strings/<string_value>", methods=["GET"])
def get_string_by_value(string_value):
    for record in storage.values():
        if record["value"].lower() == string_value.lower():
            return jsonify(record), 200
    return jsonify({"error": "String not found"}), 404


@app.route("/strings", methods=["POST"])
def create_string():
    data = request.get_json()
    if not data or "value" not in data:
        return jsonify({"error": "Missing 'value' field"}), 400

    value = data["value"]
    if not isinstance(value, str):
        return jsonify({"error": "Value must be a string"}), 422

    sha = hashlib.sha256(value.encode()).hexdigest()
    if sha in storage:
        return jsonify({"error": "String already exists"}), 409

    properties = analyze_string(value)
    record = {
        "id": sha,
        "value": value,
        "properties": properties,
        "created_at": datetime.utcnow().isoformat() + "Z"
    }

    storage[sha] = record
    return jsonify(record), 201


@app.route("/strings/<string_value>", methods=["DELETE"])
def delete_string(string_value):
    for sha, record in list(storage.items()):
        if record["value"].lower() == string_value.lower():
            del storage[sha]
            return '', 204  # No Content
    return jsonify({"error": "String not found"}), 404


@app.route("/strings", methods=["GET"])
def list_strings():
    # Parse query parameters
    q = request.args.get("q")
    is_palindrome = request.args.get("is_palindrome")
    min_length = request.args.get("min_length", type=int)
    max_length = request.args.get("max_length", type=int)
    word_count = request.args.get("word_count", type=int)
    contains_character = request.args.get("contains_character")

    if is_palindrome is not None:
        if is_palindrome.lower() not in ["true", "false"]:
            return jsonify({"error": "Invalid value for is_palindrome"}), 400
        is_palindrome = is_palindrome.lower() == "true"

    results = list(storage.values())
    filtered = []

    for record in results:
        props = record["properties"]
        value = record["value"]

        if q and q.lower() not in value.lower():
            continue
        if is_palindrome is not None and props["is_palindrome"] != is_palindrome:
            continue
        if min_length is not None and props["length"] < min_length:
            continue
        if max_length is not None and props["length"] > max_length:
            continue
        if word_count is not None and props["word_count"] != word_count:
            continue
        if contains_character and contains_character not in value:
            continue

        filtered.append(record)

    filters_applied = {
        "is_palindrome": is_palindrome,
        "min_length": min_length,
        "max_length": max_length,
        "word_count": word_count,
        "contains_character": contains_character,
    }

    return jsonify({
        "data": filtered,
        "count": len(filtered),
        "filters_applied": {k: v for k, v in filters_applied.items() if v is not None}
    }), 200


# @app.route("/strings/filter-by-natural-language", methods=["GET"])
# def natural_language_filter():
#     return jsonify({"message": "NLP filter — not implemented yet"}), 501

@app.route("/strings/filter-by-natural-language", methods=["GET"])
def natural_language_filter():
    query = request.args.get("query", "")
    if not query:
        return jsonify({"error": "Missing 'query' parameter"}), 400

    # Example input: "strings longer than 5 and palindromes"
    is_palindrome = None
    min_length = None
    max_length = None

    if re.search(r"longer than (\d+)", query):
        min_length = int(re.search(r"longer than (\d+)", query).group(1))
    if re.search(r"shorter than (\d+)", query):
        max_length = int(re.search(r"shorter than (\d+)", query).group(1))
    if "palindrome" in query.lower():
        is_palindrome = True
    if "not palindrome" in query.lower():
        is_palindrome = False

    results = [
        r for r in storage.values()
        if (min_length is None or r["properties"]["length"] > min_length)
        and (max_length is None or r["properties"]["length"] < max_length)
        and (is_palindrome is None or r["properties"]["is_palindrome"] == is_palindrome)
    ]

    return jsonify({
        "query": query,
        "filters_inferred": {
            "is_palindrome": is_palindrome,
            "min_length": min_length,
            "max_length": max_length,
        },
        "count": len(results),
        "data": results
    }), 200



# if __name__ == "__main__":
#     app.run(debug=True)

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
