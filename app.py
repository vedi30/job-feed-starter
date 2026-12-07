from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load("data/jobs.json")


def _flag(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in ("false", "0", "no", "off")


@app.get("/jobs")
def jobs():
    results = search(
        JOBS,
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
        fresher_only=_flag(request.args.get("fresher_only")),
    )
    return jsonify(count=len(results), jobs=results)


@app.get("/")
def health():
    return jsonify(status="ok", try_it="/jobs?city=Pune&q=analyst")


if __name__ == "__main__":
    app.run(debug=True)
