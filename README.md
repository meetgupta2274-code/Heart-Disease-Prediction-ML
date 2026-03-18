# CardioScan: Heart Disease Prediction using Machine Learning

[![Python Requirements](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-Web%20App-lightgrey?logo=flask)](https://flask.palletsprojects.com/)
[![Render](https://img.shields.io/badge/Deploy-Render-black?logo=render)](https://render.com/)

Heart disease is one of the leading causes of death worldwide. Early detection can significantly reduce health risks and improve patient outcomes.

This project provides a **Machine Learning-based prediction system** that determines whether a patient is likely to have heart disease based on 13 clinical attributes. It includes a trained Logistic Regression model and a professional, responsive **Flask web application** for real-time inference.

---

## 📌 Features

- **End-to-end ML Workflow**: Includes data preprocessing, model training, and a serialized Logistic Regression model (`models/heart_model.pkl`).
- **Professional Web UI**: A responsive, dark-mode web application built with HTML, CSS, and Flask.
- **Client-Side History**: Automatically saves your past predictions to your browser's local storage for easy reference via a slide-out panel.
- **Uptime Monitoring**: Includes a lightweight `/ping` route specifically designed for UptimeRobot / Uptime Kuma monitoring.
- **Legacy Streamlit App**: The original Streamlit prototype is still available in the `src/` directory.

---

## 🧠 Model & Dataset

The system uses a **Logistic Regression** model trained on the UCI Heart Disease Dataset. 

### Performance
| Metric | Score |
|---|---|
| Training Accuracy | ~85% |
| Testing Accuracy | ~82% |

### Clinical Inputs Required
The model evaluates the following 13 features:
1. **Age** (years)
2. **Sex** (1=Male, 0=Female)
3. **Chest Pain Type** (0=Typical, 1=Atypical, 2=Non-anginal, 3=Asymptomatic)
4. **Resting Blood Pressure** (mm Hg)
5. **Serum Cholesterol** (mg/dL)
6. **Fasting Blood Sugar** (> 120 mg/dL: 1=True, 0=False)
7. **Resting ECG** (0=Normal, 1=ST-T Abnormality, 2=Left Ventricular Hypertrophy)
8. **Max Heart Rate Achieved** (bpm)
9. **Exercise Induced Angina** (1=Yes, 0=No)
10. **ST Depression (Oldpeak)** (relative to rest)
11. **ST Segment Slope** (0=Upsloping, 1=Flat, 2=Downsloping)
12. **Major Vessels** (0-3 colored by fluoroscopy)
13. **Thalassemia Type** (1=Normal, 2=Fixed Defect, 3=Reversible Defect)

---

## 📁 Project Structure

```text
heart-disease-prediction-ml/
├── flask_app/                 # Flask Web Application folder
│   ├── templates/             # HTML Templates (index, result, error)
│   ├── static/                # CSS and JS (including History panel logic)
│   └── app.py                 # Main Flask application and API routes
├── models/                    # Serialized Machine Learning models
│   └── heart_model.pkl
├── dataset/                   # Raw CSV datasets
├── notebook/                  # Jupyter notebooks for EDA
├── src/                       # Legacy ML scripts and Streamlit app
│   ├── train_model.py
│   ├── predict.py
│   └── app.py
├── UI.md                      # UI/UX design guidelines
├── requirements.txt           # Python dependencies
└── README.md
```

---

## 🚀 Installation & Setup

Follow these steps to run the application locally.

### 1. Clone the Repository
```bash
git clone https://github.com/meetgupta2274-code/Heart-Disease-Prediction-ML.git
cd Heart-Disease-Prediction-ML
```

### 2. Create and Activate a Virtual Environment
**Windows:**
```powershell
python -m venv myenv
.\myenv\Scripts\activate
```
**Mac/Linux:**
```bash
python3 -m venv myenv
source myenv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🌐 Running the Applications

### Run the Flask Web App (Recommended)
This launches the professional HTML/CSS interface.
```bash
python flask_app/app.py
```
*Open your browser to `http://127.0.0.1:5000`*

### Run the Legacy Streamlit App
If you wish to use the original rapid-prototype UI:
```bash
streamlit run src/app.py
```
*Open your browser to the URL provided in the terminal (usually `http://localhost:8501`)*

### Retrain the Model (Optional)
If you update the dataset in `dataset/heart_disease_data.csv`, you can retrain the model:
```bash
python src/train_model.py
```

---

## ☁️ Deployment (Render.com)

The web application is fully configured for production deployment on Render.

1. Push your code to your GitHub repository.
2. In the Render Dashboard, create a new **Web Service**.
3. Connect your repository and configure it EXACTLY as follows:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn "flask_app.app:create_app()"`
4. In the **Advanced** section, add an Environment Variable:
   - **Key:** `PYTHONPATH`
   - **Value:** `/opt/render/project/src`
5. Click **Create Web Service**.

### Setting up Uptime Monitoring
Render's free tier spins down idle apps. To keep it awake, point a free service like [UptimeRobot](https://uptimerobot.com) to your app using the dedicated ping route:
- **URL:** `https://your-app-name.onrender.com/ping`
- **Method:** `HEAD` (or `GET`)
- **Interval:** Every 14 minutes

---

## 👨‍💻 Author

**Meet Gupta**  
B.Tech Artificial Intelligence & Machine Learning  
Mumbai University  
[GitHub Profile](https://github.com/meetgupta2274-code)
