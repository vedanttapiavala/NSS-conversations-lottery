import streamlit as st
import pandas as pd
from io import BytesIO
import random
from fuzzywuzzy import fuzz

def preprocess_geisel_names(cell_name, defined_list):
    cell_name = cell_name.strip()
    if cell_name in defined_list:
        return cell_name
    # Implementing a fuzzywuzzy algorithm to determine which med student is most likely what the student intended
    max_score = 0
    max_score_name = ""
    for geisel_name in defined_list:
        current_ratio = fuzz.ratio(cell_name, geisel_name)
        if current_ratio > max_score:
            max_score = current_ratio
            max_score_name = geisel_name
    if max_score < 80:
        return ""
    return max_score_name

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
if "undergrads_no_match" not in st.session_state:
    st.session_state.undergrads_no_match = []
if "geisels_no_match" not in st.session_state:
    st.session_state.geisels_no_match = []
if st.session_state.undergrads_no_match:
        col1.write("Undergrads Who Did Not Match:")
        for name in st.session_state.undergrads_no_match:
            col1.write(name)
med_student_names = col2.text_area("Enter Geisel student names, each on its own line.")
if st.session_state.geisels_no_match:
    col2.write("Geisel Students Available to Mentor")
    for name in st.session_state.geisels_no_match:
        col2.write(name)
matching = pd.DataFrame(columns=["Undergrad Name", "Geisel Name"])
if med_student_names.strip() and file is not None and col2.button("Generate Result"):
    # Pre-Process preferences data frame
    # The major issue is that undergraduates may misspell medical student names or use nicknames if they already know them
    # Need to also remove whitespace at the front or back of names
    med_names_list = med_student_names.split("\n")
    for row_idx in range(0,len(preferences)):
        for col_idx in range(1,len(preferences.columns)):
            preferences.iat[row_idx, col_idx] = preprocess_geisel_names(preferences.iat[row_idx, col_idx], med_names_list)
    # Lottery:
    undergrad_names = preferences.iloc[:,0].tolist()
    random.shuffle(undergrad_names)
    did_not_match = list()
    # Go through each undergrad
    for name in undergrad_names:
        name_row = (preferences[preferences.iloc[:,0] == name]).iloc[0]
        for i in range(1,len(name_row)):
            preference_name = name_row.iloc[i]
            # Could not understand what med student the undergrad wanted as a mentor in this case
            if preference_name == "":
                continue
            # If this Geisel student hasn't already been paired
            if not (matching["Geisel Name"] == preference_name).any():
                # Then match them to this undergrad
                matching.loc[len(matching)] = [name, preference_name]
                break
            if i == len(name_row)-1:
                # Student did not match to any Geisel mentor
                did_not_match.append(name)
    out = BytesIO()
    matching.to_excel(out, index=False, engine="openpyxl")
    out.seek(0)
    # Download the results as an Excel file using the correct MIME type
    col2.download_button(
        label="Download Excel",
        data=out,
        file_name="NSSGeiselStudentPairing.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    # Undergrad Students who didn't match
    if did_not_match:
        col1.write("Undergrads Who Did Not Match:")
        for name in did_not_match:
            col1.write(name)
    st.session_state.undergrads_no_match = did_not_match
    geisel_available = list()
    for geisel_name in med_names_list:
        if geisel_name not in matching["Geisel Name"].tolist():
            geisel_available.append(geisel_name)
    if geisel_available:
        col2.write("Geisel Students Available to Mentor")
        for name in geisel_available:
            col2.write(name)
    st.session_state.geisels_no_match = geisel_available