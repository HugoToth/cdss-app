"""
Funcții helper pentru procesarea imaginilor și inferență cu modelele Keras.
"""

import os
import time
import numpy as np
import tensorflow as tf

IMG_SIZE = (224, 224)


def load_and_preprocess_image(file_storage) -> np.ndarray:
    """
    Citește un fișier imagine din Flask FileStorage,
    redimensionează la 224×224 și returnează un tensor numpy [1, 224, 224, 3].
    """

    raw_bytes = file_storage.read()
    file_storage.seek(0)  # resetăm pointerul pentru salvarea ulterioară pe disk

    img = tf.image.decode_image(raw_bytes, channels=3, expand_animations=False)
    img = tf.image.resize(img, IMG_SIZE)
    img = tf.expand_dims(img, axis=0)  # batch dimension
    return img.numpy()


def predict_with_calibration(model, image: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    """
    Rulează predicția și aplică temperature scaling pe probabilitățile softmax.
    Temperature > 1.0 → distribuție mai uniformă (mai puțin overconfident).
    Temperature = 1.0 → fără calibrare (softmax original).
    """
    probs = model.predict(image, verbose=0)[0]
    if temperature != 1.0:
        logits = np.log(probs + 1e-10)
        scaled = logits / temperature
        exp_scaled = np.exp(scaled - np.max(scaled))
        probs = exp_scaled / np.sum(exp_scaled)
    return probs


def run_inference(model, image_array: np.ndarray, class_names: list,
                  threshold: float = 0.5, temperature: float = 1.0) -> dict:
    """
    Rulează inferența pe un model Keras binar și returnează rezultatele.
    class_names: ['clasa_negativa', 'clasa_pozitiva'] (index 0 = sănătos, index 1 = boală)
    """

    start = time.perf_counter()
    probs = predict_with_calibration(model, image_array, temperature)
    elapsed_ms = (time.perf_counter() - start) * 1000

    neg_label = class_names[0]
    pos_label = class_names[1]

    prob_neg = float(probs[0])
    prob_pos = float(probs[1])

    rezultat = pos_label if prob_pos >= threshold else neg_label
    confidence = prob_pos if rezultat == pos_label else prob_neg

    return {
        "rezultat_ai": rezultat,
        "confidence": round(confidence, 4),
        f"prob_{neg_label}": round(prob_neg, 4),
        f"prob_{pos_label}": round(prob_pos, 4),
        "inference_time_ms": round(elapsed_ms, 2),
    }