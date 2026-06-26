import csv
import io
import random
import secrets
import time

from faker import Faker
from flask import Flask, redirect, render_template, request, send_file, url_for


app = Flask(__name__)
fake = Faker("ja_JP")

CARE_LEVELS = [
    "要支援1",
    "要支援2",
    "要介護1",
    "要介護2",
    "要介護3",
    "要介護4",
    "要介護5",
]

MAX_COUNT = 5000
PREVIEW_TTL_SECONDS = 30 * 60
generated_cache = {}


def cleanup_cache():
    now = time.time()
    expired_tokens = [
        token
        for token, payload in generated_cache.items()
        if now - payload["created_at"] > PREVIEW_TTL_SECONDS
    ]
    for token in expired_tokens:
        generated_cache.pop(token, None)


def parse_count(raw_count):
    try:
        count = int(raw_count)
    except (TypeError, ValueError):
        return None, "生成人数は数値で入力してください。"

    if count < 1 or count > MAX_COUNT:
        return None, "生成人数は1〜5000人の範囲で入力してください。"

    return count, None


def generate_name(gender):
    if gender == "男性" and hasattr(fake, "name_male"):
        return fake.name_male()
    if gender == "女性" and hasattr(fake, "name_female"):
        return fake.name_female()
    return fake.name()


def generate_users(count, include_address, include_care_level):
    rows = []
    for index in range(1, count + 1):
        gender = random.choice(["男性", "女性"])
        row = {
            "ID": f"U{index:05d}",
            "氏名": generate_name(gender),
            "性別": gender,
            "年齢": random.randint(65, 99),
        }

        if include_address:
            row["住所"] = fake.address().replace("\n", " ")

        if include_care_level:
            row["要介護度"] = random.choice(CARE_LEVELS)

        rows.append(row)

    return rows


def build_columns(include_address, include_care_level):
    columns = ["ID", "氏名", "性別", "年齢"]
    if include_address:
        columns.append("住所")
    if include_care_level:
        columns.append("要介護度")
    return columns


@app.route("/", methods=["GET", "POST"])
def index():
    cleanup_cache()

    form = {
        "count": request.form.get("count", "50"),
        "include_address": request.form.get("include_address") == "on",
        "include_care_level": request.form.get("include_care_level") == "on",
    }

    if request.method == "GET":
        form["count"] = "50"
        form["include_address"] = True
        form["include_care_level"] = True
        return render_template("index.html", form=form)

    count, error = parse_count(form["count"])
    if error:
        return render_template("index.html", form=form, error=error)

    rows = generate_users(
        count=count,
        include_address=form["include_address"],
        include_care_level=form["include_care_level"],
    )
    columns = build_columns(form["include_address"], form["include_care_level"])
    token = secrets.token_urlsafe(24)
    generated_cache[token] = {
        "created_at": time.time(),
        "columns": columns,
        "rows": rows,
    }

    return render_template(
        "index.html",
        form=form,
        rows=rows,
        columns=columns,
        token=token,
    )


@app.route("/download/<token>", methods=["POST"])
def download_csv(token):
    cleanup_cache()
    payload = generated_cache.get(token)
    if not payload:
        return redirect(url_for("index"))

    text_buffer = io.StringIO(newline="")
    writer = csv.DictWriter(text_buffer, fieldnames=payload["columns"])
    writer.writeheader()
    writer.writerows(payload["rows"])

    binary_buffer = io.BytesIO(text_buffer.getvalue().encode("utf-8-sig"))
    binary_buffer.seek(0)

    return send_file(
        binary_buffer,
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name="dummy_users.csv",
    )


if __name__ == "__main__":
    app.run(debug=True)
