import os.path
from fileinput import filename

import spacy
import fitz
import re




nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = " "
    for page in doc:
        text+=page.get_text()
    return text

def redact_pii(text):

    # for detecting named entities using spacy
    doc = nlp(text)
    redacted_text = text

    #redacted names, orgs, etc

    for ent in doc.ents:
        if ent.label_ in ["PERSON","ORG", "GPE"]:
            redacted_text=redacted_text.replace(ent.text, "[REDACTED]")

        #REDACTED MAILS
        redacted_text = re.sub(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", "[MAIL REDACTED]",redacted_text)
        #redacted contact number
        redacted_text= re.sub(r"\b\d{13}\b|\b\d{3}[-.\s]??\d{3}[-.\s]??\d{4}\b", "[CONTACT REDACTED]", redacted_text)
        #redacted urls
        redacted_text = re.sub(r"http[s]?://\S+", "[URL REDACTED]", redacted_text)

        return  redacted_text

def save_redacted_text(text, original_path, output_dir="output"):
    #first extract the basename
    filename = os.path.splitext(os.path.basename(original_path))[0]
    #now create the output path
    output_path = os.path.join(output_dir, f"{filename}_redacted.txt")
    #check whether the output directory exists
    os.makedirs(output_dir, exist_ok=True)
    #now save the file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"Redacted file saved at: {output_path}")
    return  output_path

if __name__=="__main__":
    file_path = "data/ashusinghresume.pdf"  # Put your resume here
    text = extract_text_from_pdf(file_path)
    redacted = redact_pii(text)
    save_redacted_text(redacted,file_path)




