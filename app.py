from flask import Flask, render_template, request
import os
from PyPDF2 import PdfReader
from docx import Document
from job_roles import job_roles

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


def extract_text(file_path):
    text = ""

    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text()

    elif file_path.endswith(".docx"):
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text

    return text.lower()


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        role = request.form["role"]
        file = request.files["resume"]

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        resume_text = extract_text(filepath)

        required_skills = job_roles.get(role, [])
        matched = []

        for skill in required_skills:
            if skill.lower() in resume_text:
                matched.append(skill)

        score = int((len(matched) / len(required_skills)) * 100) if required_skills else 0

        return render_template(
            "result.html",
            role=role,
            score=score,
            matched=matched,
            missing=[s for s in required_skills if s not in matched]
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)