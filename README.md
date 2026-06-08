# CDSS — Clinical Decision Support System

Sistem de suport pentru decizia clinică bazat pe rețele neuronale convoluționale compacte pentru clasificarea leziunilor cutanate (melanom benign/malignant).

## Structura proiectului

```
cdss-app/
├── backend/
│   ├── app/
│   │   ├── __init__.py          # Flask app factory
│   │   ├── config.py            # Configurare
│   │   ├── models/
│   │   │   ├── db.py            # SQLAlchemy models (Medic, Pacient, Investigatie)
│   │   │   └── ml_models.py     # Registru + loader modele Keras
│   │   ├── routes/
│   │   │   ├── auth.py          # Register, Login, Logout, Me
│   │   │   ├── pacienti.py      # CRUD pacienți + căutare
│   │   │   ├── investigatii.py  # Upload + inferență + CRUD
│   │   │   ├── dashboard.py     # Sumar dashboard
│   │   │   └── models_info.py   # Lista modelelor ML disponibile
│   │   └── utils/
│   │       ├── cnp.py           # Validare CNP românesc
│   │       └── inference.py     # Preprocess imagine + rulare model
│   ├── models/                  # Fișierele .keras (copiază din Kaggle)
│   ├── uploads/                 # Imaginile uploadate
│   ├── requirements.txt
│   ├── run.py                   # Entry point
│   └── .env.example
└── frontend/                    # Angular (TBD)
```

## Setup Backend

### 1. Cerințe
- Python 3.10+
- PostgreSQL 14+

### 2. Creare baza de date PostgreSQL

```sql
CREATE USER cdss_user WITH PASSWORD 'cdss_pass';
CREATE DATABASE cdss_db OWNER cdss_user;
```

### 3. Instalare dependențe

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 4. Configurare

```bash
cp .env.example .env
# Editează .env cu valorile dorite
```

### 5. Adaugă modelele ML

Copiază fișierele `.keras` din Kaggle în directorul `backend/models/`:
- `best_vres_small.keras`
- `best_efficientnet.keras`

### 6. Pornire server

```bash
python run.py
# sau cu debug:
FLASK_DEBUG=1 python run.py
```

Serverul pornește pe `http://localhost:5000`.

## API Endpoints

| Metodă | Rută | Descriere |
|--------|------|-----------|
| POST | `/api/auth/register` | Înregistrare cont medic |
| POST | `/api/auth/login` | Autentificare → JWT token |
| POST | `/api/auth/logout` | Deconectare |
| GET | `/api/auth/me` | Date medic autentificat |
| GET | `/api/pacienti` | Lista pacienți (+ `?search=`) |
| POST | `/api/pacienti` | Adaugă pacient |
| GET | `/api/pacienti/:id` | Detalii pacient + investigații |
| PUT | `/api/pacienti/:id` | Actualizare pacient |
| DELETE | `/api/pacienti/:id` | Ștergere pacient |
| POST | `/api/investigatii` | Upload + inferență AI |
| GET | `/api/investigatii/:id` | Detalii investigație |
| PATCH | `/api/investigatii/:id` | Actualizare notă doctor |
| GET | `/api/investigatii/imagine/:path` | Servire imagine |
| GET | `/api/models` | Lista modelelor ML |
| GET | `/api/dashboard` | Sumar dashboard |
