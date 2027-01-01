# Rainfall Intensity Classification

A Flask web application that uses a trained Random Forest classifier to classify rainfall intensity from rainfall, humidity and temperature measurements.

## Technology stack
- Python and Flask
- Pandas, NumPy and scikit-learn
- HTML, CSS and JavaScript

## Project structure
```
.
├── app.py
├── rainfall_model.pkl
├── requirements.txt
├── train_model.py
├── dataset/
│   └── rainfall.csv
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Run locally
1. Open a terminal in the project folder.
2. Create a virtual environment: `python -m venv venv`
3. Activate it in Windows PowerShell: `.\venv\Scripts\Activate.ps1`
4. Install dependencies: `python -m pip install -r requirements.txt`
5. Start the app: `python app.py`
6. Open http://127.0.0.1:5000

## API endpoints
- `GET /` — dashboard page
- `GET /api/health` — application health check
- `GET /api/dashboard` — dataset summary and class distribution
- `POST /api/predict` — predict a class from JSON fields: `rainfall`, `humidity`, `temperature`

The prediction probabilities are the class probabilities returned by the trained model; they are not a guarantee of real-world rainfall.
