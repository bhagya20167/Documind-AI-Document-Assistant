from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
#1.Read PDF
reader=PdfReader("sample.pdf")
#2.Extract text
text=""
for page in reader.pages:
    page_text=page.extract_text()
    if page_text:
        text+=page_text+ "\n"
#3.create text splitter
text_splitter=RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)
#4.split the document
chunks=text_splitter.split_text(text)
#5.display chunks
print("Total chunks:",len(chunks))
for i, chunk in enumerate(chunks):
    print(f"\n---chunk {i+1} ---")
    print(chunk)