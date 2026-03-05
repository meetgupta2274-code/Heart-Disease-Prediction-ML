import numpy as np
import pickle

model = pickle.load(open("models/heart_model.pkl", "rb"))

input_data = (57,1,0,130,131,0,1,115,1,1.2,1,1,3)

input_array = np.asarray(input_data).reshape(1,-1)

prediction = model.predict(input_array)

if prediction[0] == 0:
    print("The Person does NOT have Heart Disease")
else:
    print("The Person HAS Heart Disease")