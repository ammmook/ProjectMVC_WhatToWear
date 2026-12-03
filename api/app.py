import numpy as np
from PIL import Image
from tensorflow import keras
from keras.models import load_model
from flask import Flask, request, jsonify

app = Flask(__name__)

model = load_model('xception_clothing_lr0004_v5.keras')   # clothing
model2 = load_model('xception_pattern_lr0001_v1.keras')   # pattern

subjects = {
    0: ("SC010", "blazer", "CG004"),
    1: ("SC011", "coat", "CG004"),
    2: ("SC009", "dress", "CG003"),
    3: ("SC013", "hoodie", "CG004"),
    4: ("SC012", "jacket", "CG004"),
    5: ("SC006", "jeans", "CG002"),
    6: ("SC004", "longsleeve", "CG001"),
    7: ("SC005", "pants", "CG002"),
    8: ("SC002", "polo", "CG001"),
    9: ("SC001", "shirt", "CG001"),
    10: ("SC007", "shorts", "CG002"),
    11: ("SC008", "skirt", "CG002"),
    12: ("SC014", "sweater", "CG004"),
    13: ("SC003", "t-shirt", "CG001"),
}

categories = {
    "CG001": "top",
    "CG002": "bottoms",
    "CG003": "dress",
    "CG004": "outwear"
}

status_map = {
    "SC001": ("T01", "formal"),        # shirt
    "SC002": ("T02", "semi-formal"),   # polo
    "SC003": ("T03", "casual"),        # t-shirt
    "SC004": ("T02", "semi-formal"),   # longsleeve
    "SC005": ("T01", "formal"),        # pants
    "SC006": ("T02", "semi-formal"),   # jeans
    "SC007": ("T03", "casual"),        # shorts
    "SC008": ("T01", "formal"),        # skirt
    "SC009": ("T01", "formal"),        # dress
    "SC010": ("T01", "formal"),        # blazer
    "SC011": ("T01", "formal"),        # coat
    "SC012": ("T03", "casual"),        # jacket
    "SC013": ("T03", "casual"),        # hoodie
    "SC014": ("T03", "casual"),        # sweater
}

formality_levels = ["T01", "T02", "T03"] 

def adjust_formality(subject_id, pattern):
    status_id, _ = status_map[subject_id]
    if pattern == 1:
        try:
            idx = formality_levels.index(status_id)
            if idx < len(formality_levels) - 1:
                new_status_id = formality_levels[idx + 1]
            else:
                new_status_id = status_id
        except ValueError:
            new_status_id = status_id
    else:
        new_status_id = status_id

    return new_status_id

def preprocess_image(image):
    image = image.resize((299, 299))
    image = np.asarray(image)
    image = np.expand_dims(image, axis=0)
    image = image / 127.5 - 1.0
    return image

import sys
import os

class SuppressStdout:
    def __enter__(self):
        self._original_stdout = sys.stdout
        sys.stdout = open(os.devnull, 'w')

    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stdout.close()
        sys.stdout = self._original_stdout

@app.route('/predict', methods=['POST'])
def predict():
    file = request.files['file']
    img = Image.open(file.stream)

    processed_image = preprocess_image(img)

    with SuppressStdout():
        preds = model.predict(processed_image)
        preds2 = model2.predict(processed_image)

    class_id = preds[0].argmax()
    subject_id, _, category_id = subjects[class_id]

    preds2 = model2.predict(processed_image)
    pattern_class = int(preds2[0].argmax())

    pattern = 0 if pattern_class == 5 else 1
    formality_id = adjust_formality(subject_id, pattern)

    response = {
        "subject_id": subject_id,
        "category_id": category_id,
        "pattern": pattern,
        "formality_id": formality_id,
    }

    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True)