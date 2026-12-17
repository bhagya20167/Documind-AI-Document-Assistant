from flask import Flask,render_template,request,jsonify
from agent import run_agent
from rag import get_answer
from document_processor import process_pdf,get_all_documents,delete_document
import os
import uuid
from werkzeug.utils import secure_filename
app=Flask(__name__)
#configure upload settings
app.config["UPLOAD_FOLDER"]="uploads"
app.config["MAX_CONTENT_LENGTH"]=10*1024*1024

# Create uploads folder if it doesn't exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
@app.route("/")
def home():
    return render_template("index.html")
@app.route("/chat",methods=["POST"])
def chat():
    data=request.get_json()
    question=data.get("message","").strip()
    document_id=data.get("document_id")
    if not question:
        return jsonify({"error":"please enter a question"}),400
    try:
        if document_id:
            answer=get_answer(question,document_id)
        else:
            answer=run_agent(question)
        return jsonify({
            "answer":answer
        })
    except Exception as e:
        return jsonify({
            "error":str(e)
        }),500

@app.route("/upload", methods=["POST"])
def upload():

    if "file" not in request.files:
        return jsonify({"error": "No file selected"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Please select a file"}), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are allowed"}), 400

    original_filename = secure_filename(file.filename)

    if not original_filename:
        return jsonify({"error": "Invalid filename"}), 400

    # Generate a unique filename
    unique_filename = f"{uuid.uuid4().hex}_{original_filename}"

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        unique_filename
    )

    try:
        file.save(filepath)

        total_chunks = process_pdf(filepath)

        return jsonify({
            "message": "PDF uploaded successfully!",
            "filename": original_filename,
            "total_chunks": total_chunks
        })

    except Exception as e:

        if os.path.exists(filepath):
            os.remove(filepath)

        return jsonify({
            "error": str(e)
        }), 500


@app.route("/documents", methods=["GET"])
def documents():

    all_documents = get_all_documents()

    return jsonify({
        "documents": all_documents
    })


@app.route("/delete-document/<document_id>", methods=["DELETE"])
def remove_document(document_id):

    deleted = delete_document(document_id)

    if not deleted:
        return jsonify({
            "error": "Document not found"
        }), 404

    return jsonify({
        "message": "Document deleted successfully"
    })

if __name__=="__main__":
    app.run(debug=True)

                       