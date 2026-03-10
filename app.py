import streamlit as st
import pandas as pd
import pytesseract
from PIL import Image
from datetime import datetime

st.title(" Intelligent Consumer Product Safety Scanner ")

st.info(
"This system analyzes ingredients in daily-use products and compares them with a user's allergy profile to detect harmful chemicals and provide safety recommendations."
)

st.sidebar.title("System Dashboard")

st.sidebar.write("Project: Consumer Product Safety Scanner")

st.sidebar.write("Features:")
st.sidebar.write("✔ Ingredient Detection")
st.sidebar.write("✔ Allergy Matching")
st.sidebar.write("✔ Safety Score")

st.sidebar.write("---")

st.sidebar.write("Supported Products:")
st.sidebar.write("• Soap")
st.sidebar.write("• Shampoo")
st.sidebar.write("• Toothpaste")
st.sidebar.write("• Energy Drinks")
st.sidebar.write("• Detergents")

st.write("Upload a product ingredient label to check if it is safe.")

product_name = st.text_input("Enter Product Name")

st.subheader(" User Health Profile ")

user_allergies = st.text_input(
    "Enter your allergies (comma separated)",
    "Sodium Lauryl Sulfate, Paraben"
)

user_allergy_list = [a.strip() for a in user_allergies.split(",")]

# Load databases
allergy_db = pd.read_csv("allergy_db.csv")
ingredient_db = pd.read_csv("ingredient_db.csv")

allergies = allergy_db["allergy"].tolist()

# Upload image
uploaded_file = st.file_uploader("Upload Product Ingredient Label", type=["png","jpg","jpeg"])


# Optional manual input (helps demo if OCR fails)
manual_text = st.text_area("Or paste ingredient list manually")

check_button = st.button(" Check Product Safety ")

text = ""

if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, caption="Product Label")

    st.write(" Extracting ingredients... ")
    text = pytesseract.image_to_string(image)

if manual_text:
    text = manual_text

if check_button and text != "":
    
    st.subheader("Detected Ingredients")
    st.write(text)

    warnings = []

    for allergy in user_allergy_list:
        if allergy.lower() in text.lower():
            warnings.append(allergy)

    st.subheader("Safety Result")

    st.subheader("⚗ Chemical Risk Analysis")

    risk_level = "Low"

    if len(warnings) == 0:
        risk_level = "Low"
    elif len(warnings) == 1:
        risk_level = "Moderate"
    elif len(warnings) >= 2:
        risk_level = "High"

    st.write("Risk Level:", risk_level)

    if warnings:

        st.error("⚠ Unsafe Ingredients Detected")

        for w in warnings:
            risk = ingredient_db.loc[
                ingredient_db["ingredient"] == w, "risk"
            ].values

            if len(risk) > 0:
                st.write(f"• {w} → {risk[0]}")
            else:
                st.write(f"• {w}")

        safety_score = 100 - (len(warnings)*25)

    else:
        st.success(" Product appears safe ")
        safety_score = 100

    st.write("Safety Score:", safety_score,"%")

    if safety_score >= 80:
        st.success("🟢 Verdict: Safe Product")
    elif safety_score >= 50:
        st.warning("🟡 Verdict: Use with caution")
    else:
        st.error("🔴 Verdict: Unsafe Product")

    # Save scan history
    history = pd.DataFrame({
        "time":[datetime.now()],
        "ingredients":[text],
        "score":[safety_score]
    })

    history.to_csv("scan_history.csv",mode="a",header=False,index=False)