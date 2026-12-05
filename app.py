import html
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

MAKERWORLD_API = "https://api.bambulab.com/v1/search-service/select/design2"


def get_models(keyword):
    params = {
        "keyword": keyword,
        "orderBy": "score",
        "designType": 0,
        "isFromSearchList": "true",
        "offset": 0,
        "limit": 20,
    }

    headers = {
        "User-Agent": "Mozilla/5.0",
        "x-bbl-app-source": "makerworld",
        "Accept": "application/json",
    }

    response = requests.get(
        MAKERWORLD_API, params=params, headers=headers, timeout=30
    )
    response.raise_for_status()
    data = response.json()

    models = []
    for item in data.get("hits", []):
        name = item.get("title") or item.get("name")
        model_id = item.get("id")

        if not name or not model_id:
            continue

        image = (
            item.get("coverUrl")
            or item.get("cover")
            or item.get("cover_url")
            or ""
        )

        if isinstance(image, dict):
            image = image.get("url", "")

        if image and image.startswith("//"):
            image = "https:" + image
        elif image and image.startswith("/"):
            image = "https://makerworld.com" + image

        creator_data = item.get("designCreator") or {}
        if not isinstance(creator_data, dict):
            creator_data = {}

        creator = (
            creator_data.get("name")
            or creator_data.get("username")
            or "MakerWorld creator"
        )

        slug = item.get("slug", "")

        models.append({
            "name": name,
            "description": html.unescape(item.get("summary") or ""),
            "creator": creator,
            "image": image,
            "url": (
                "https://makerworld.com/en/models/"
                + str(model_id) + "-" + str(slug)
            ),
        })

    return models


@app.after_request
def add_cors_headers(response):
    # Allows the GitHub Pages front end to call this public search API.
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/", methods=["GET"])
def home():
    return "FindPrint search server is running!"


@app.route("/api/search", methods=["GET", "OPTIONS"])
def search():
    if request.method == "OPTIONS":
        return ("", 204)

    keyword = request.args.get("q", "").strip()
    if not keyword:
        return jsonify({"models": []})

    try:
        return jsonify({"models": get_models(keyword)})
    except requests.RequestException as error:
        return jsonify({"error": "MakerWorld request failed: " + str(error)}), 502
    except (ValueError, TypeError) as error:
        return jsonify({"error": "Could not read MakerWorld response: " + str(error)}), 502


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
