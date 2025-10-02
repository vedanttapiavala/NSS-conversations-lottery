import streamlit as st
import pandas as pd
from io import BytesIO
import random

st.title("NSS Conversations Lottery")
col1, col2 = st.columns(2)
# File Upload
col1.subheader("Upload")
file = col1.file_uploader("Upload the list of undergrads and their choices",
    type=["xlsx","csv"],
    help="""The file should contain one column where the name includes \"Name\" representing undergraduate names
    (such as \"Your Name\" or \"Undergrad Name\"). There should also be columns representing student choices
    that include \"1st,\" \"2nd,\" etc. up to 5th (such as \"1st choice\").""")
if file is not None:
    if file.name.lower().endswith(".csv"):
        preferences = pd.read_csv(file)
    else:
        preferences = pd.read_excel(file)
# Pre-Process preferences data frame
# The major issue is that undergraduates may misspell medical student names or use nicknames if they already know them
