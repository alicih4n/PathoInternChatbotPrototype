import os
import json
from fpdf import FPDF

class ProjectPDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 12)
        self.cell(0, 10, self.title_text, border=False, ln=1, align='C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')

def convert_text_to_pdf(filepath, output_path):
    pdf = ProjectPDF()
    pdf.title_text = os.path.basename(filepath)
    pdf.add_page()
    pdf.set_font("Courier", size=10)
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            # Replace characters that might not be in the default font
            content = content.encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 5, content)
    except Exception as e:
        pdf.multi_cell(0, 10, f"Error reading file: {str(e)}")
        
    pdf.output(output_path)

def convert_notebook_to_pdf(filepath, output_path):
    pdf = ProjectPDF()
    pdf.title_text = os.path.basename(filepath)
    pdf.add_page()
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            nb = json.load(f)
            
        for cell in nb.get('cells', []):
            cell_type = cell.get('cell_type')
            source = "".join(cell.get('source', []))
            # Replace non-latin-1 characters
            source = source.encode('latin-1', 'replace').decode('latin-1')
            
            if cell_type == 'markdown':
                pdf.set_font("helvetica", size=11)
                pdf.multi_cell(0, 6, source)
                pdf.ln(2)
            elif cell_type == 'code':
                pdf.set_font("Courier", size=9)
                pdf.set_fill_color(240, 240, 240)
                pdf.multi_cell(0, 5, source, fill=True)
                pdf.ln(2)
                
                # Check for output
                outputs = cell.get('outputs', [])
                for out in outputs:
                    if out.get('output_type') == 'stream':
                        text = "".join(out.get('text', []))
                        text = text.encode('latin-1', 'replace').decode('latin-1')
                        pdf.set_font("Courier", 'I', size=8)
                        pdf.set_fill_color(255, 255, 255)
                        pdf.multi_cell(0, 4, text)
                        pdf.ln(1)
    except Exception as e:
        pdf.set_font("helvetica", 'B', 12)
        pdf.multi_cell(0, 10, f"Error converting notebook: {str(e)}")
        
    pdf.output(output_path)

def is_binary(filepath):
    try:
        with open(filepath, 'tr') as check_file:
            check_file.read(1024)
            return False
    except:
        return True

def main():
    root_dir = os.getcwd()
    exclude_dirs = {'.git', '.venv', 'data', '__pycache__', '.pytest_cache', '.idea', '.vscode'}
    exclude_files = {'convert_to_pdf.py'}
    
    pdf_dir = os.path.join(root_dir, "Source PDFs")
    if not os.path.exists(pdf_dir):
        os.makedirs(pdf_dir)
        
    for root, dirs, files in os.walk(root_dir):
        # Filter directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs and d != "Source PDFs"]
        
        for file in files:
            if file in exclude_files or file.startswith('.'):
                if file != '.gitignore': # We want .gitignore
                    continue
            
            # Skip existing pdfs for processing
            if file.endswith('.pdf'):
                continue
            
            filepath = os.path.join(root, file)
            
            if is_binary(filepath) and not file.endswith('.ipynb'):
                print(f"Skipping binary file: {file}")
                continue
                
            # Save into the Source PDFs folder
            rel_path = os.path.relpath(filepath, root_dir)
            pdf_filename = os.path.splitext(rel_path.replace(os.sep, '_'))[0] + ".pdf"
            output_path = os.path.join(pdf_dir, pdf_filename)
            
            print(f"Converting {file} to Source PDFs/{pdf_filename}...")
            
            if file.endswith('.ipynb'):
                convert_notebook_to_pdf(filepath, output_path)
            else:
                convert_text_to_pdf(filepath, output_path)

def cleanup():
    # Helper to clean up the double extension files if they were created
    root_dir = os.getcwd()
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            if file.endswith('.pdf') and '.' in file[:-4]:
                # Files like script.py.pdf
                path = os.path.join(root, file)
                os.remove(path)

if __name__ == "__main__":
    cleanup()
    main()
