import streamlit as st
import numpy as np
import pickle

# Page config
st.set_page_config(
    page_title="Heart Disease Predictor",
    page_icon="❤️",
    layout="wide"
)

# Load model
model = pickle.load(open("models/heart_model.pkl", "rb"))

# Title
st.title("❤️ Heart Disease Prediction System")
st.write("This AI model predicts whether a person has heart disease based on medical attributes.")

st.sidebar.header("Patient Information")

age = st.sidebar.number_input("Age")
sex = st.sidebar.selectbox("Sex (1=Male, 0=Female)", [1,0])
cp = st.sidebar.selectbox("Chest Pain Type", [0,1,2,3])
trestbps = st.sidebar.number_input("Resting Blood Pressure")
chol = st.sidebar.number_input("Cholesterol")
fbs = st.sidebar.selectbox("Fasting Blood Sugar >120", [0,1])
restecg = st.sidebar.selectbox("Rest ECG", [0,1,2])
thalach = st.sidebar.number_input("Max Heart Rate Achieved")
exang = st.sidebar.selectbox("Exercise Induced Angina", [0,1])
oldpeak = st.sidebar.number_input("ST Depression")
slope = st.sidebar.selectbox("Slope", [0,1,2])
ca = st.sidebar.selectbox("Major Vessels", [0,1,2,3])
thal = st.sidebar.selectbox("Thal", [1,2,3])

# Layout columns
col1, col2 = st.columns(2)

with col1:
    st.subheader("Patient Inputs")
    st.write({
        "Age": age,
        "Cholesterol": chol,
        "Blood Pressure": trestbps,
        "Max Heart Rate": thalach
    })

with col2:
    st.subheader("Prediction Result")

if st.sidebar.button("Predict Heart Disease"):

    input_data = [
        age, sex, cp, trestbps, chol, fbs,
        restecg, thalach, exang, oldpeak,
        slope, ca, thal
    ]

    input_array = np.asarray(input_data).reshape(1,-1)

    prediction = model.predict(input_array)

    if prediction[0] == 1:
        st.error("⚠️ High Risk of Heart Disease")
    else:
        st.success("✅ No Heart Disease Detected")