import os
import re
import csv
import zipfile
from typing import List, Optional
from pathlib import Path
import PyPDF2
from docx import Document
import pandas as pd

class FileParser:
    """Service to parse different file formats and extract text"""
    
    @staticmethod
    def parse_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")
    
    @staticmethod
    def parse_docx(file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            raise Exception(f"Error parsing DOCX: {str(e)}")
    
    @staticmethod
    def parse_txt(file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
            return text
        except Exception as e:
            raise Exception(f"Error parsing TXT: {str(e)}")
    
    @staticmethod
    def parse_csv(file_path: str) -> str:
        """Extract text from CSV file"""
        try:
            df = pd.read_csv(file_path)
            # Convert dataframe to text representation
            text = df.to_string(index=False)
            return text
        except Exception as e:
            raise Exception(f"Error parsing CSV: {str(e)}")
    
    @staticmethod
    def parse_doc(file_path: str) -> str:
        """Extract text from DOC file (legacy Word format)"""
        try:
            # Note: python-docx only supports .docx, not .doc
            # For .doc files, you might need to convert them first or use another library like textract
            # For now, we'll try to read as text (may not work for binary DOC files)
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                    text = file.read()
                if text.strip():
                    return text
            except:
                pass
            
            raise Exception("DOC format (legacy Word) is not directly supported. Please convert to DOCX first or install textract library.")
        except Exception as e:
            raise Exception(f"Error parsing DOC: {str(e)}")
    
    @staticmethod
    def parse_file(file_path: str) -> str:
        """Parse file based on extension"""
        file_extension = Path(file_path).suffix.lower()
        
        if file_extension == '.pdf':
            return FileParser.parse_pdf(file_path)
        elif file_extension == '.docx':
            return FileParser.parse_docx(file_path)
        elif file_extension == '.doc':
            return FileParser.parse_doc(file_path)
        elif file_extension == '.txt':
            return FileParser.parse_txt(file_path)
        elif file_extension == '.csv':
            return FileParser.parse_csv(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")

