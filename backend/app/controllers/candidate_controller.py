import os
import re
import tempfile
import zipfile
import shutil
from typing import List, Dict, Tuple
from pathlib import Path
from fastapi import UploadFile, File, HTTPException
from app.services.file_parser import FileParser
from app.services.name_extractor import NameExtractor
import csv
import io

class CandidateController:
    """Controller for candidate name extraction operations"""
    
    # Supported file extensions
    SUPPORTED_EXTENSIONS = ['.pdf', '.docx', '.doc', '.txt', '.csv', '.zip']
    
    # Domain names to remove from filenames
    DOMAIN_PREFIXES = ['naukri', 'linkedin', 'linkedin_', 'linkedin-', 'hirist', 'indeed', 'monster', 'shine', 'foundit']
    
    def __init__(self):
        self.file_parser = FileParser()
        self.name_extractor = NameExtractor()
    
    async def process_files(self, files: List[UploadFile]) -> Tuple[bytes, str]:
        """
        Process uploaded files (including zip files), remove domain names from filenames,
        and return processed files in a zip archive.
        
        Returns:
            Tuple of (zip_bytes, filename)
        """
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        errors = []
        processed_files = []
        
        # Create temporary directories
        with tempfile.TemporaryDirectory() as temp_dir:
            upload_dir = os.path.join(temp_dir, "upload")
            output_dir = os.path.join(temp_dir, "output")
            os.makedirs(upload_dir, exist_ok=True)
            os.makedirs(output_dir, exist_ok=True)
            
            # Process each uploaded file
            for file in files:
                try:
                    file_extension = os.path.splitext(file.filename)[1].lower()
                    
                    # Handle zip files
                    if file_extension == '.zip':
                        await self._process_zip_file(file, upload_dir, output_dir, errors)
                    else:
                        # Handle individual files
                        await self._process_single_file(file, upload_dir, output_dir, errors)
                        
                except Exception as e:
                    errors.append(f"{file.filename}: {str(e)}")
            
            # Create output zip file
            zip_path = os.path.join(temp_dir, "processed_files.zip")
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files_list in os.walk(output_dir):
                    for file_name in files_list:
                        file_path = os.path.join(root, file_name)
                        arcname = os.path.relpath(file_path, output_dir)
                        zipf.write(file_path, arcname)
            
            # Read zip file as bytes
            with open(zip_path, 'rb') as f:
                zip_bytes = f.read()
        
        return zip_bytes, "processed_files.zip"
    
    async def _process_zip_file(self, file: UploadFile, upload_dir: str, output_dir: str, errors: List[str]):
        """Extract and process files from a zip archive"""
        # Save zip file
        zip_path = os.path.join(upload_dir, file.filename)
        with open(zip_path, 'wb') as f:
            content = await file.read()
            f.write(content)
        
        # Extract zip file
        extract_dir = os.path.join(upload_dir, "extracted")
        os.makedirs(extract_dir, exist_ok=True)
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # Process each file in the extracted zip
            for root, dirs, files_list in os.walk(extract_dir):
                for file_name in files_list:
                    file_path = os.path.join(root, file_name)
                    file_ext = os.path.splitext(file_name)[1].lower()
                    
                    if file_ext in self.SUPPORTED_EXTENSIONS and file_ext != '.zip':
                        # Sanitize filename and copy to output
                        sanitized_name = self._sanitize_filename(file_name)
                        output_path = os.path.join(output_dir, sanitized_name)
                        shutil.copy2(file_path, output_path)
        except Exception as e:
            errors.append(f"Error processing zip {file.filename}: {str(e)}")
    
    async def _process_single_file(self, file: UploadFile, upload_dir: str, output_dir: str, errors: List[str]):
        """Process a single uploaded file"""
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in self.SUPPORTED_EXTENSIONS:
            errors.append(f"{file.filename}: Unsupported file format")
            return
        
        # Save uploaded file temporarily
        temp_file_path = os.path.join(upload_dir, file.filename)
        with open(temp_file_path, 'wb') as temp_file:
            content = await file.read()
            temp_file.write(content)
        
        # Sanitize filename and copy to output
        sanitized_name = self._sanitize_filename(file.filename)
        output_path = os.path.join(output_dir, sanitized_name)
        shutil.copy2(temp_file_path, output_path)
    
    async def extract_names_from_files(self, files: List[UploadFile]) -> dict:
        """Extract candidate names from uploaded files (for backward compatibility)"""
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        all_names = []
        errors = []
        
        # Create temporary directory for uploaded files
        with tempfile.TemporaryDirectory() as temp_dir:
            upload_dir = os.path.join(temp_dir, "upload")
            os.makedirs(upload_dir, exist_ok=True)
            
            for file in files:
                try:
                    file_extension = os.path.splitext(file.filename)[1].lower()
                    
                    # Handle zip files
                    if file_extension == '.zip':
                        # Extract zip and process files
                        zip_path = os.path.join(upload_dir, file.filename)
                        with open(zip_path, 'wb') as f:
                            content = await file.read()
                            f.write(content)
                        
                        extract_dir = os.path.join(upload_dir, "extracted")
                        os.makedirs(extract_dir, exist_ok=True)
                        
                        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                            zip_ref.extractall(extract_dir)
                        
                        # Process extracted files
                        for root, dirs, files_list in os.walk(extract_dir):
                            for file_name in files_list:
                                file_path = os.path.join(root, file_name)
                                file_ext = os.path.splitext(file_name)[1].lower()
                                
                                if file_ext in self.SUPPORTED_EXTENSIONS and file_ext != '.zip':
                                    try:
                                        text = self.file_parser.parse_file(file_path)
                                        names = self.name_extractor.extract_names(text, use_nlp=False)
                                        all_names.extend(names)
                                    except Exception as e:
                                        errors.append(f"{file_name}: {str(e)}")
                    else:
                        # Handle individual files
                        if file_extension not in self.SUPPORTED_EXTENSIONS:
                            errors.append(f"{file.filename}: Unsupported file format")
                            continue
                        
                        temp_file_path = os.path.join(upload_dir, file.filename)
                        with open(temp_file_path, 'wb') as temp_file:
                            content = await file.read()
                            temp_file.write(content)
                        
                        text = self.file_parser.parse_file(temp_file_path)
                        names = self.name_extractor.extract_names(text, use_nlp=False)
                        all_names.extend(names)
                    
                except Exception as e:
                    errors.append(f"{file.filename}: {str(e)}")
        
        # Remove duplicates while preserving order
        unique_names = []
        seen = set()
        for name in all_names:
            if name.lower() not in seen:
                unique_names.append(name)
                seen.add(name.lower())
        
        return {
            "names": unique_names,
            "total_count": len(unique_names),
            "message": f"Successfully extracted {len(unique_names)} unique names",
            "errors": errors if errors else None
        }

    def _sanitize_filename(self, filename: str) -> str:
        """
        Remove domain/platform prefixes (e.g., Naukri,foundit, LinkedIn, Hirist) and collapse separators
        so the file name reflects only the candidate-specific portion.
        """
        if not filename:
            return "upload"

        name, ext = os.path.splitext(filename)
        
        # Remove all domain prefixes (case-insensitive)
        cleaned = name
        for domain in self.DOMAIN_PREFIXES:
            # Remove domain prefix with various separators
            patterns = [
                rf'(?i)^{re.escape(domain)}[\s_\-]+',  # Start of name
                rf'(?i)[\s_\-]+{re.escape(domain)}[\s_\-]+',  # Middle
                rf'(?i)[\s_\-]+{re.escape(domain)}$',  # End
            ]
            for pattern in patterns:
                cleaned = re.sub(pattern, ' ', cleaned)
        
        # Collapse leftover separators/whitespace
        cleaned = re.sub(r'[\s_\-]+', '_', cleaned).strip('_')
        
        # Remove any remaining domain mentions
        for domain in self.DOMAIN_PREFIXES:
            cleaned = re.sub(rf'(?i)\b{re.escape(domain)}\b', '', cleaned)
        
        # Final cleanup
        cleaned = re.sub(r'[\s_\-]+', '_', cleaned).strip('_')
        
        if not cleaned:
            cleaned = "upload"

        return f"{cleaned}{ext}"
    
    def generate_csv(self, names: List[str]) -> str:
        """Generate CSV content from names list"""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Candidate Name"])
        for name in names:
            writer.writerow([name])
        return output.getvalue()

