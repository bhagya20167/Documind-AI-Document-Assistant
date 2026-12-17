from pypdf import PdfReader
from pypdf.errors import EmptyFileError
import os
file_path ="sample.pdf"
try:
    #check whether file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError("PDF file not found!")
    #check whether file is empty
    if os.path.getsize(file_path)==0:
        raise ValueError("PDF file is empty!")
    #Read PDF
    reader=PdfReader(file_path)
    #get the total number of pages
    print("Total pages:",len(reader.pages))
    #extract text from pdf
    text=""
    for page in  reader.pages:
        page_text=page.extract_text()
        if page_text:
            text+=page_text + "\n"
    #display extracted text
    print("\nExtracted Document content:")
    print(text)
except(FileNotFoundError,ValueError,EmptyFileError) as e:
    print("Error:",e)