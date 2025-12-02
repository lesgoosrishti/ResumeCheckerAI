from flask import Flask, render_template, request
import docx
import re
import PyPDF2

app = Flask(__name__)

# Function to extract text from .docx
def extract_from_docx(file):
    doc = docx.Document(file)
    return "\n".join([para.text for para in doc.paragraphs])

# Function to extract text from .pdf
def extract_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

# Function to analyze resume text
def analyze_resume(text):
    feedback = []

    if "education" not in text.lower():
        feedback.append("❌ Missing 'Education' section.")
    else:
        feedback.append("✅ Education section found.")

    if "skills" not in text.lower():
        feedback.append("❌ Missing 'Skills' section.")
    else:
        feedback.append("✅ Skills section found.")

    if "experience" not in text.lower():
        feedback.append("❌ Missing 'Experience' section.")
    else:
        feedback.append("✅ Experience section found.")

    # Contact details with regex
    email_found = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    phone_found = re.search(r"(\+?\d{1,3}[-.\s]?)?\d{10}", text)

    if email_found and phone_found:
        feedback.append("✅ Contact details (email + phone) found.")
    elif email_found:
        feedback.append("⚠️ Email found, but phone number missing.")
    elif phone_found:
        feedback.append("⚠️ Phone number found, but email missing.")
    else:
        feedback.append("❌ Contact details missing.")

    return feedback


@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    if request.method == "POST":
        file = request.files["resume"]
        if file:
            if file.filename.endswith(".docx"):
                text = extract_from_docx(file)
                results = analyze_resume(text)
            elif file.filename.endswith(".pdf"):
                text = extract_from_pdf(file)
                results = analyze_resume(text)
            else:
                results = ["❌ Please upload a valid .docx or .pdf file."]
    return render_template("index.html", results=results)


if __name__ == "__main__":
    app.run(debug=True)
