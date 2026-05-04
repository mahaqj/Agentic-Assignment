import pypdf

reader = pypdf.PdfReader('Assignment3.pdf')
text = ''.join(page.extract_text() for page in reader.pages)

with open('pdf_output.txt', 'w', encoding='utf-8') as f:
    f.write(text)
