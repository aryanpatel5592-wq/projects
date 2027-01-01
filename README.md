# Rainfall Intensity Classification

A machine-learning web application that classifies rainfall intensity using rainfall, humidity, and temperature measurements.

## Technology stack
- Python
- Flask
- Pandas, NumPy, scikit-learn and SciPy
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
1. Create and activate a Python virtual environment.
2. Install dependencies: `python -m pip install -r requirements.txt`
3. Start the application: `python app.py`
4. Open http://127.0.0.1:5000 in your browser.

The prediction endpoint accepts rainfall (mm), humidity (%) and temperature (°C).
