import fitz

def summarize_pdf(file_path):
    pdf = fitz.open(file_path)
    text = "".join([page.get_text() for page in pdf])
    return text[:1000] + "... (summary)"

"""
This script reads a PDF file and creates a quick text summary. 
It uses the PyMuPDF (fitz) library to open the PDF and extract text 
from each page. Then it joins all the text together into one string 
and returns only the first 1000 characters, followed by '... (summary)'. 
This is a simple way to preview the main content of a PDF without 
loading the entire document.
"""
