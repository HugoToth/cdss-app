"""
Încarcă modelele Keras o singură dată la pornirea serverului și le expune
printr-un registru simplu (dict).
"""

import os
import logging
import numpy as np  
import tensorflow as tf

logger = logging.getLogger(__name__)

T_EFFICIENTNET = float(os.environ.get("T_EFFICIENTNET", 1.0))

# Registrul global: { model_key: keras.Model }
loaded_models: dict = {}

# Metadata expusă pe endpoint-ul GET /api/models
MODEL_REGISTRY = [
    # === MELANOM ===
    {
        "key": "melanom-vres",
        "filename": "melanoma/best_vres_small.keras",
        "display_name": "VRES-CNN (Compact)",
        "condition": "melanom",
        "class_names": ["benign", "malignant"],
        "params_k": 39.6,
        "accuracy": 0.916,
        "description": "Model compact (39k parametri) - rapid, robust pe imagini din surse diverse",
        "temperature": 1.0,
    },
    {
        "key": "melanom-efficientnet",
        "filename": "melanoma/best_efficientnet.keras",
        "display_name": "EfficientNetV2 (Preantrenat)",
        "condition": "melanom",
        "class_names": ["benign", "malignant"],
        "params_k": 5922,
        "accuracy": 0.912,
        "description": "Model preantrenat (5.9M parametri) - performanță optimă pe imagini dermatoscopice",
        "temperature": T_EFFICIENTNET,
    },
    # === GLAUCOM ===
    {
        "key": "glaucoma-vres",
        "filename": "glaucoma/best_vres_xl.keras",
        "display_name": "VRES-CNN (Compact)",
        "condition": "glaucoma",
        "class_names": ["normal", "glaucoma"],
        "params_k": 109.1,
        "accuracy": 0.91,
        "description": "Model compact (109k parametri) pentru detectia glaucomului din imagini fundus",
        "temperature": 1.0,
    },
    # === CANCER COLON ===
    {
        "key": "colon-vres",
        "filename": "colon/best_vres_med.keras",
        "display_name": "VRES-CNN (Compact)",
        "condition": "colon_cancer",
        "class_names": ["benign", "malignant"],
        "params_k": 41.7,
        "accuracy": 0.995,
        "description": "Model compact (42k parametri) pentru clasificarea histopatologică colon",
        "temperature": 1.0,
    },
    {
        "key": "colon-efficientnet",
        "filename": "colon/best_efficientnet.keras",
        "display_name": "EfficientNetV2 (Preantrenat)",
        "condition": "colon_cancer",
        "class_names": ["benign", "malignant"],
        "params_k": 5922,
        "accuracy": 0.99,
        "description": "Model preantrenat (5.9M parametri) pentru histopatologie colon",
        "temperature": T_EFFICIENTNET,
    },
]


def load_all_models(models_dir: str) -> None:
    """Încarcă toate modelele din MODEL_REGISTRY. Apelat o singură dată la startup."""

    for entry in MODEL_REGISTRY:
        path = os.path.join(models_dir, entry["filename"])
        if os.path.exists(path):
            logger.info("Se încarcă modelul %s din %s …", entry["key"], path)
            model = tf.keras.models.load_model(path)
            loaded_models[entry["key"]] = model
            logger.info("Modelul %s încărcat cu succes.", entry["key"])
        else:
            logger.warning(
                "Fișierul %s nu a fost găsit. Modelul %s NU va fi disponibil.",
                path,
                entry["key"],
            )

    # Warmup - o inferență dummy pe fiecare model pentru a evita latența la prima cerere reală
    dummy_input = np.zeros((1, 224, 224, 3), dtype=np.float32)
    for key, model in loaded_models.items():
        logger.info("Warmup inferență pentru %s …", key)
        model.predict(dummy_input, verbose=0)   


def get_model(key: str):
    """Returnează modelul Keras deja încărcat sau None."""
    return loaded_models.get(key)


def get_registry_info() -> list[dict]:
    """Returnează metadata modelelor (fără obiectul Keras, pt. endpoint API)."""
    info = []
    for entry in MODEL_REGISTRY:
        info.append(
            {
                "key": entry["key"],
                "display_name": entry["display_name"],
                "condition": entry["condition"],
                "class_names": entry["class_names"],
                "params_k": entry["params_k"],
                "accuracy": entry["accuracy"],
                "description": entry["description"],
                "available": entry["key"] in loaded_models,
            }
        )
    return info
