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
    help="""The file should contain one column (on the very left) where the name includes \"Name\" representing undergraduate names
    (such as \"Your Name\" or \"Undergrad Name\"). There should also be columns representing student choices
    that include \"1st,\" \"2nd,\" etc. up to 5th (such as \"1st choice\") sequentially rightward.""")
if file is not None:
    if file.name.lower().endswith(".csv"):
        preferences = pd.read_csv(file)
    else:
        preferences = pd.read_excel(file)
med_student_names = col2.text_area("Enter Geisel student names, each on its own line.")
matching = pd.DataFrame(columns=["Undergrad Name", "Geisel Name"])
if med_student_names.strip() and file is not None and col2.button("Generate Result"):
    # Pre-Process preferences data frame
    # The major issue is that undergraduates may misspell medical student names or use nicknames if they already know them
    # Need to also remove whitespace at the front or back of names
    # Lottery:
    undergrad_names = preferences.iloc[:,0].tolist()
    random.shuffle(undergrad_names)
    for name in undergrad_names:
        name_row = (preferences[preferences.iloc[:,0] == name]).iloc[0]
        for i in range(1,len(name_row)):
            preference_name = name_row.iloc[i]
            if not (matching["Geisel Name"] == preference_name).any():
                matching.loc[len(matching)] = [name, preference_name]
                break
            if i == len(name_row)-1:
                st.write(f"{name} did not match.")
    st.write(matching)