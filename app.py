from flask import Flask, request, jsonify, session, send_file
from flask_cors import CORS
from itsdangerous import URLSafeTimedSerializer
import os, io, uuid
from PyPDF2 import PdfReader, PdfWriter
import fitz  
from PIL import Image
import config
from flask import render_template, send_from_directory
import base64


app = Flask(__name__)
app.config.from_object(config)
CORS(app)

s = URLSafeTimedSerializer(app.config["SECRET_KEY"])

TEMP_FOLDER = os.path.join(config.UPLOAD_FOLDER, "temp_states")
os.makedirs(TEMP_FOLDER, exist_ok=True)

def get_pdf_history():
    return session.setdefault("pdf_states", [])

def save_pdf_state(pdf_bytes):
    state_id = str(uuid.uuid4()) + ".pdf"
    state_path = os.path.join(TEMP_FOLDER, state_id)
    with open(state_path, "wb") as f:
        f.write(pdf_bytes)
    history = get_pdf_history()
    history.append(state_path)
    session["pdf_states"] = history[-5:]  # Keep last 5

def load_pdf_state(index=-1):
    history = get_pdf_history()
    if not history:
        return None
    state_path = history[index]
    with open(state_path, "rb") as f:
        return f.read()

def save_pdf_to_bytes(pdf_writer):
    pdf_bytes = io.BytesIO()
    pdf_writer.write(pdf_bytes)
    pdf_bytes.seek(0)
    return pdf_bytes.getvalue()

# ---------- Routes ----------
'''@app.route("/")
def index():
    return send_from_directory(".", "index.html")'''

@app.route("/")
def index():
    return render_template("index.html")

'''@app.route("/editpdf", methods=["GET", "POST"])
def edit_pdf():
    if request.method == "POST":
        action = request.form.get("action")

#upload_file
        if action == "upload":
            file = request.files.get("file")
            if not file:
                return jsonify({"error": "No file uploaded"}), 400
            filepath = os.path.join(config.UPLOAD_FOLDER, file.filename)
            file.save(filepath)

            with open(filepath, "rb") as f:
                session["pdf_states"] = [f.read()]
            return jsonify({"message": "PDF uploaded"})

        if "pdf_states" not in session:
            return jsonify({"error": "No PDF in session"}), 400

#Rotate_page
        if action == "rotate":
            current_pdf = io.BytesIO(session["pdf_states"][-1])
            reader = PdfReader(current_pdf)
            writer = PdfWriter()
            page_num = int(request.form.get("page", 0))
            rotation = int(request.form.get("rotation", 90))

            for i, page in enumerate(reader.pages):
                if i == page_num:
                    page.rotate(rotation)
                writer.add_page(page)

            session["pdf_states"].append(save_pdf_to_bytes(writer))
            if len(session["pdf_states"]) > 5:
                session["pdf_states"].pop(0)
            return jsonify({"message": f"Page {page_num} rotated {rotation}°"})

#Delete_page
        elif action == "delete":
            current_pdf = io.BytesIO(session["pdf_states"][-1])
            reader = PdfReader(current_pdf)
            writer = PdfWriter()
            page_num = int(request.form.get("page", 0))

            for i, page in enumerate(reader.pages):
                if i != page_num:
                    writer.add_page(page)

            session["pdf_states"].append(save_pdf_to_bytes(writer))
            if len(session["pdf_states"]) > 5:
                session["pdf_states"].pop(0)
            return jsonify({"message": f"Page {page_num} deleted"})

#Crop_page
        elif action == "crop":
            current_pdf = io.BytesIO(session["pdf_states"][-1])
            reader = PdfReader(current_pdf)
            writer = PdfWriter()
            page_num = int(request.form.get("page", 0))
            x0 = float(request.form.get("x0", 0))
            y0 = float(request.form.get("y0", 0))
            x1 = float(request.form.get("x1", 100))
            y1 = float(request.form.get("y1", 100))

            for i, page in enumerate(reader.pages):
                if i == page_num:
                    page.mediabox.lower_left = (x0, y0)
                    page.mediabox.upper_right = (x1, y1)
                writer.add_page(page)

            session["pdf_states"].append(save_pdf_to_bytes(writer))
            if len(session["pdf_states"]) > 5:
                session["pdf_states"].pop(0)
            return jsonify({"message": f"Page {page_num} cropped"})

#Extract_page
        elif action == "extract":
            current_pdf = io.BytesIO(session["pdf_states"][-1])
            reader = PdfReader(current_pdf)
            page_num = int(request.form.get("page", 0))
            page = reader.pages[page_num]

            img = pil_image_from_pdf_page(page)
            img_bytes = io.BytesIO()
            img.save(img_bytes, format="PNG")
            img_bytes.seek(0)

            return send_file(
                img_bytes,
                mimetype="image/png",
                as_attachment=True,
                download_name=f"page_{page_num}.png"
            )

#Organize_pdf
        elif action == "organize":
            order_str = request.form.get("order")
            if not order_str:
                return jsonify({"error": "No order specified"}), 400

            new_order = list(map(int, order_str.split(",")))

            current_pdf = io.BytesIO(session["pdf_states"][-1])
            reader = PdfReader(current_pdf)
            writer = PdfWriter()

            for idx in new_order:
                if 0 <= idx < len(reader.pages):
                    writer.add_page(reader.pages[idx])

            session["pdf_states"].append(save_pdf_to_bytes(writer))
            if len(session["pdf_states"]) > 5:
                session["pdf_states"].pop(0)

            return jsonify({"message": "Pages reorganized"})


#Undo
        elif action == "undo":
            if len(session["pdf_states"]) <= 1:
                return jsonify({"error": "Nothing to undo"}), 400
            session["pdf_states"].pop()
            return jsonify({"message": "Undo done"})


        elif action in ["share", "export"]:
            pdf_bytes = session["pdf_states"][-1]
            download_path = os.path.join(config.DOWNLOAD_FOLDER, "edited.pdf")

            with open(download_path, "wb") as f:
                f.write(pdf_bytes)

            if action == "export":
                return send_file(
                    io.BytesIO(pdf_bytes),
                    mimetype="application/pdf",
                    as_attachment=True,
                    download_name="edited.pdf"
                )

            return jsonify({"message": f"PDF saved for {action}"})

    return jsonify({"message": "Send POST request with action"})'''

'''@app.route("/extract_pdf", methods=["POST"])
def extract_pdf():
    pdf_bytes = load_pdf_state() #no
    if not pdf_bytes:
        return jsonify({"error": "No PDF loaded"}), 400 #no
    
    if 'file' in request.files:
        file = request.files['file']
        pdf_bytes = file.read()
        save_pdf_state(pdf_bytes)  # store it in session
    else:
        pdf_bytes = load_pdf_state()
        if not pdf_bytes:
            return jsonify({"error": "No PDF loaded"}), 400

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    extracted_pages = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text")
        images = [] #no
        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            base_image = doc.extract_image(xref)
            img_bytes = base_image["image"]
            img_base64 = f"data:image/{base_image['ext']};base64," + \
                         base_image["image"].encode("base64").decode("utf-8") \
                         if hasattr(base_image["image"], 'encode') else ""
            images.append({
                "index": img_index,
                "ext": base_image["ext"],
                "data": img_base64
            })
        extracted.append({
            "page": page_num,
            "text": text,
            "images": images
        })
    return jsonify({"pages": extracted}) #no
        text_blocks = [{"text": text}] if text.strip() else []

        # Extract images
        images_list = []
        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            base_image = doc.extract_image(xref)
            img_bytes = base_image["image"]

            img_base64 = base64.b64encode(img_bytes).decode("utf-8")
            images_list.append({
                "index": img_index,
                "image_data": img_base64
            })

        extracted_pages.append({
            "page": page_num,
            "text_blocks": text_blocks,
            "images": images_list
        })

    return jsonify({"pages": extracted_pages})'''

@app.route("/extract_pdf", methods=["POST"])
def extract_pdf():
    if 'file' in request.files:
        file = request.files['file']
        pdf_bytes = file.read()
        save_pdf_state(pdf_bytes)
    else:
        pdf_bytes = load_pdf_state()
        if not pdf_bytes:
            return jsonify({"error": "No PDF loaded"}), 400

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    extracted_pages = []

    for page_num, page in enumerate(doc, start=1):
        page_info = {
            "page": page_num,
            "width": page.rect.width,
            "height": page.rect.height,
            "text_blocks": [],
            "images": []
        }

        # Extract text blocks with formatting
        text_dict = page.get_text("dict")
        for block in text_dict["blocks"]:
            if "lines" in block:
                for line in block["lines"]:
                    for span in line["spans"]:
                        page_info["text_blocks"].append({
                            "text": span["text"],
                            "x": span["bbox"][0],
                            "y": span["bbox"][1],
                            "width": span["bbox"][2] - span["bbox"][0],
                            "height": span["bbox"][3] - span["bbox"][1],
                            "font": span["font"],
                            "size": span["size"],
                            "color": "#{:06x}".format(span["color"])
                        })

        # Extract images with position
        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            base_image = doc.extract_image(xref)
            img_bytes = base_image["image"]
            img_base64 = base64.b64encode(img_bytes).decode("utf-8")

            # Find position in page
            for img_block in text_dict["blocks"]:
                if "image" in img_block:
                    bbox = img_block["bbox"]
                    page_info["images"].append({
                        "index": img_index,
                        "image_data": img_base64,
                        "x": bbox[0],
                        "y": bbox[1],
                        "width": bbox[2] - bbox[0],
                        "height": bbox[3] - bbox[1]
                    })

        extracted_pages.append(page_info)

    return jsonify({"pages": extracted_pages})


# ---------- Init ----------
if __name__ == "__main__":
    os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(config.DOWNLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)
