#❤️ Heart Disease Prediction using Machine Learning

---

## 📌 Project Overview

Heart disease is one of the leading causes of death worldwide. Early detection can significantly reduce health risks and improve patient outcomes.

This project builds a **Machine Learning-based prediction system** that determines whether a person is likely to have heart disease based on various medical attributes.

The system uses a **Logistic Regression model** trained on a medical dataset and provides predictions through an **interactive Streamlit web application**.

This repository demonstrates a **complete end-to-end Machine Learning workflow**, including:

* Data preprocessing
* Model training
* Model evaluation
* Model serialization
* Prediction system
* Interactive web application

---

# 🧠 Machine Learning Model

The model used in this project is:

**Logistic Regression**

Logistic Regression is widely used in **binary classification problems**, especially in healthcare applications because it provides:

* Good interpretability
* Efficient training
* Reliable classification performance

### Model Performance

| Metric            | Score |
| ----------------- | ----- |
| Training Accuracy | ~85%  |
| Testing Accuracy  | ~82%  |

*(Exact accuracy may vary depending on train-test split.)*

---

# 📊 Dataset Information

Dataset: **Heart Disease Dataset**

The dataset contains several medical attributes related to heart health.

| Attribute               | Description                       |
| ----------------------- | --------------------------------- |
| Age                     | Age of the patient                |
| Sex                     | Gender of the patient             |
| Chest Pain Type         | Type of chest pain experienced    |
| Resting Blood Pressure  | Blood pressure at rest            |
| Cholesterol             | Serum cholesterol level           |
| Fasting Blood Sugar     | Blood sugar level                 |
| Resting ECG             | Electrocardiographic results      |
| Max Heart Rate          | Maximum heart rate achieved       |
| Exercise Induced Angina | Chest pain during exercise        |
| Oldpeak                 | ST depression induced by exercise |
| Slope                   | Slope of peak exercise ST segment |
| CA                      | Number of major vessels colored   |
| Thal                    | Blood disorder type               |

### Target Variable

| Value | Meaning                |
| ----- | ---------------------- |
| 0     | No Heart Disease       |
| 1     | Heart Disease Detected |

---

# ⚙️ Technologies Used

The project uses the following technologies:

* **Python**
* **NumPy**
* **Pandas**
* **Scikit-Learn**
* **Streamlit**

---

# 📁 Project Structure

```
heart-disease-prediction-ml
│
├── dataset
│   └── heart_disease_data.csv
│
├── models
│   └── heart_model.pkl
│
├── notebook
│   └── Heart_Disease_Prediction.ipynb
│
├── src
│   ├── train_model.py
│   ├── predict.py
│   └── app.py
│
├── screenshots
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

# 🚀 Installation and Setup

Follow these steps to run the project locally.

## 1️⃣ Clone the Repository

```bash
git clone https://github.com/meetgupta2274-code/Heart-Disease-Prediction-ML.git
cd heart-disease-prediction-ml
```

---

## 2️⃣ Create Virtual Environment

```bash
python -m venv myenv
```

Activate environment

Windows:

```bash
myenv\Scripts\activate
```

Mac / Linux:

```bash
source myenv/bin/activate
```

---

## 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🏋️ Train the Model

Run the training script:

```bash
python src/train_model.py
```

This will:

* Train the Logistic Regression model
* Save the trained model to

```
models/heart_model.pkl
```

Training is required **only once unless the dataset changes**.

---

# 🔮 Run Prediction Script

To test predictions using Python:

```bash
python src/predict.py
```

The script will output whether the person **has heart disease or not**.

---

# 🌐 Run the Web Application

Start the Streamlit application:

```bash
streamlit run src/app.py
```

Open the app in your browser:

```
http://localhost:8501
```

The web interface allows users to input medical attributes and receive **instant predictions**.

---

# 🖥️ Web Application Features

The Streamlit web application provides:

* User-friendly medical input form
* Real-time heart disease prediction
* Clear risk classification
* Interactive interface

Prediction Output Example:

```
⚠️ High Risk of Heart Disease
```

or

```
✅ No Heart Disease Detected
```

---

# 📦 Requirements

Main dependencies used:

* Python
* NumPy
* Pandas
* Scikit-Learn
* Streamlit

Install using:

```bash
pip install -r requirements.txt
```

---

# 🔮 Future Improvements

Potential improvements for this project include:

* Hyperparameter tuning
* Model comparison (Random Forest, XGBoost)
* Model explainability (SHAP)
* Visualization dashboard
* Docker containerization
* Cloud deployment

---

# ☁️ Deployment Options

The application can be deployed using:

* **Streamlit Cloud**
* **HuggingFace Spaces**
* **AWS**
* **Render**
* **Docker**

---

# 👨‍💻 Author

**Meet Gupta**

B.Tech Artificial Intelligence & Machine Learning
Mumbai University

GitHub:

https://github.com/meetgupta2274-code

---

# ⭐ Support

If you found this project useful, please give it a **⭐ on GitHub**.
