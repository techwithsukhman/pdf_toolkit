import customtkinter as ctk
import pikepdf
from PIL import Image
from CTkMessagebox import CTkMessagebox
import webbrowser
from tkinter import filedialog
import os
from pdf2docx import Converter

def mergefunc():
    selected_folder = filedialog.askdirectory(title="Select Folder containing PDFs")
    if not selected_folder:
        return

    pdf_files = []
    for root, dirs, files in os.walk(selected_folder):
        for file in files:
            if file.lower().endswith('.pdf'):
                full_path = os.path.join(root, file)
                pdf_files.append(full_path)
                
    pdf_files.sort()

    if not pdf_files:
        CTkMessagebox(
            title="No PDFs Found", 
            message="No files ending in .pdf were found.\n\nTip: Make sure the files have a .pdf extension and you have permission to read the folder.", 
            icon="warning"
        )
        return

    output_file = filedialog.asksaveasfilename(
        title="Save Merged PDF As",
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not output_file:
        return

    try:
        with pikepdf.Pdf.new() as target_pdf:
            for file_path in pdf_files:
                with pikepdf.Pdf.open(file_path) as source_pdf:
                    target_pdf.pages.extend(source_pdf.pages)
            target_pdf.save(output_file)
        CTkMessagebox(title="Success", message=f"Successfully merged {len(pdf_files)} PDFs!", icon="check")
    except Exception as e:
       CTkMessagebox(title="Error", message=f"Failed to merge PDFs.\nError: {e}", icon="cancel")


# NEW FUNCTION: Handles asking for a file, a folder, and splitting pages automatically
def splitfunc():
    # 1. Ask the user to select the PDF file they want to split
    source_file = filedialog.askopenfilename(
        title="Select PDF File to Split",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not source_file:
        return

    # 2. Ask the user to select the folder where split pages should be saved
    destination_folder = filedialog.askdirectory(
        title="Select Folder to Save Split Pages"
    )
    if not destination_folder:
        return

    # 3. Perform the split operation page by page
    try:
        # FIX: Explicitly fetching the clean filename string
        raw_filename = os.path.basename(source_file)
        base_name = os.path.splitext(raw_filename)[0]  # <-- [0] extracts pure text
        
        with pikepdf.open(source_file) as source_pdf:
            total_pages = len(source_pdf.pages)
            
            for index, page in enumerate(source_pdf.pages):
                page_number = index + 1
                
                with pikepdf.Pdf.new() as single_page_pdf:
                    single_page_pdf.pages.append(page)
                    
                    # Clean file path construction for Linux Mint
                    output_filename = f"{base_name}_Page_{page_number}.pdf"
                    output_path = os.path.join(destination_folder, output_filename)
                    
                    single_page_pdf.save(output_path)
                    
        CTkMessagebox(
            title="Success", 
            message=f"Successfully split the document into {total_pages} individual page files!", 
            icon="check"
        )
        
    except Exception as e:
        CTkMessagebox(
            title="Error", 
            message=f"Failed to split the PDF file.\nError: {e}", 
            icon="cancel"
        )

def compressfunc():
    # 1. Ask user to select the PDF file to compress
    source_file = filedialog.askopenfilename(
        title="Select PDF File to Compress",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not source_file:
        return

    # 2. Ask user where to save the optimized file
    output_file = filedialog.asksaveasfilename(
        title="Save Compressed PDF As",
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not output_file:
        return

    # 3. Perform compression using pikepdf
    try:
        # Get the original file size in bytes
        initial_size = os.path.getsize(source_file)

        with pikepdf.open(source_file) as pdf:
            # Purge detached metadata or dangling resources
            pdf.remove_unreferenced_resources()
            
            # FIXED: Removed linearize=True to prevent engine layout crashes
            pdf.save(
                output_file, 
                normalize_content=True,     # Merges content streams together
                object_stream_mode=pikepdf.ObjectStreamMode.generate # Generates compressed object streams
            )
        
        # Calculate space saved
        final_size = os.path.getsize(output_file)
        saved_bytes = initial_size - final_size
        
        # Convert sizes to Megabytes for display
        mb_saved = max(0.0, saved_bytes / (1024 * 1024))

        CTkMessagebox(
            title="Success", 
            message=f"PDF Compressed successfully!\nSpace Saved: {mb_saved:.2f} MB", 
            icon="check"
        )
        
    except Exception as e:
        CTkMessagebox(
            title="Error", 
            message=f"Failed to compress PDF file.\nError: {e}", 
            icon="cancel"
        )



def convert_pdf_to_word():
    # 1. Ask the user to select the input PDF file
    source_file = filedialog.askopenfilename(
        title="Select PDF File to Convert",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not source_file:
        return

    # 2. Ask the user where to save the generated Word document
    output_file = filedialog.asksaveasfilename(
        title="Save Word Document As",
        defaultextension=".docx",
        filetypes=[("Word Documents", "*.docx")]
    )
    if not output_file:
        return

    # 3. Initialize the conversion pipeline
    try:
        # Display an informational message box if conversion takes a moment
        # note: for long documents, a standard loading indicator is ideal
        cv = Converter(source_file)
        
        # Convert all pages (start=0, end=None implies the full document)
        cv.convert(output_file, start=0, end=None)
        cv.close()  # Clean up memory resources
        
        CTkMessagebox(
            title="Success", 
            message="PDF converted to Word document successfully!", 
            icon="check"
        )
        
    except Exception as e:
        CTkMessagebox(
            title="Error", 
            message=f"Failed to convert PDF file.\nError: {e}", 
            icon="cancel"
        )


class ProtectWindow(ctk.CTkToplevel):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.title("Protect PDF with Password")
        self.geometry("450x300")
        self.resizable(False, False)
        self.transient(master)
        
        self.lift()
        self.focus_force()
        self.after(100, self.grab_set)
        
        self.title_label = ctk.CTkLabel(self, text="Protect PDF With Password", font=("Arial", 18, "bold"), text_color="#1F6AA5")
        self.title_label.pack(pady=(20, 10))
        
        self.password_label = ctk.CTkLabel(self, text="Enter Password:", font=("Arial", 14))
        self.password_label.pack(pady=2)

        self.pass_entry = ctk.CTkEntry(self, width=250, show="*")
        self.pass_entry.pack(pady=5)
        
        self.act_btn = ctk.CTkButton(self, text="Select PDF & Encrypt", command=self.protect_pdf)
        self.act_btn.pack(pady=20)

    def protect_pdf(self):
        password = self.pass_entry.get().strip()
        if not password:
            CTkMessagebox(title="Warning", message="Please enter a password first!", icon="warning")
            return
            
        source_file = filedialog.askopenfilename(title="Select PDF To Protect", filetypes=[("PDF Files", "*.pdf")])
        if not source_file:
            return
            
        output_file = filedialog.asksaveasfilename(title="Save Protected PDF As", filetypes=[("PDF Files", "*.pdf")], defaultextension=".pdf")
        if not output_file:
            return    
            
        try:
            with pikepdf.open(source_file) as pdf:
                Encryption = pikepdf.Encryption(user=password, owner=password, allow=pikepdf.Permissions(accessibility=True))
                pdf.save(output_file, encryption=Encryption)
                
            CTkMessagebox(title="Success", message="PDF is successfully encrypted and saved", icon="check")
            self.destroy()
        except Exception as e:
            CTkMessagebox(title="Error", message="Failed to Protect PDF", icon="cancel")


class AboutWindow(ctk.CTkToplevel):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.title("About")
        self.geometry("450x350")
        self.resizable(False, False)
        self.transient(master)
        self.after(100, self.grab_set)
        
        self.title_label = ctk.CTkLabel(self, text="Rimjhim PDF Toolkit", font=("Arial", 22, "bold"), text_color="#1F6AA5")
        self.title_label.pack(pady=(20, 10))
        self.dev_label = ctk.CTkLabel(self, text="Developer: Sukhmandeep Singh", font=("Arial", 18, "bold"))
        self.dev_label.pack(pady=5)
        self.yt_btn = ctk.CTkButton(self, text="🎥 YouTube: TechWithSukhman", fg_color="transparent", text_color="#D22B2B", font=("Arial", 14, "underline"), hover=False, command=lambda: webbrowser.open("https://www.youtube.com/@TechWithSukhman"))
        self.yt_btn.pack(pady=2)
        self.web_btn = ctk.CTkButton(self, text="🌐 Website: https://techwithsukhman2026.blogspot.com/", fg_color="transparent", text_color="#1F6AA5", font=("Arial", 14, "underline"), hover=False, command=lambda: webbrowser.open("https://techwithsukhman2026.blogspot.com/"))
        self.web_btn.pack(pady=2)
        self.ver_label = ctk.CTkLabel(self, text="Version: 1.0.0", font=("Arial", 14), text_color="gray")
        self.ver_label.pack(pady=15)
        self.close_btn = ctk.CTkButton(self, text="Close", width=100, fg_color="red", hover_color="#1F6AA5", command=self.destroy)
        self.close_btn.pack(pady=(10, 20))


class PdfApp(ctk.CTk):
    def __init__(self, **kwargs):
        super().__init__()
        self.title("Rimjhim PDF Toolkit")
        self.geometry("800x420")
        self.about_btn = ctk.CTkButton(self, text="About", fg_color="red", command=self.showAbout)
        self.about_btn.pack(anchor="ne", pady=5, padx=4)
        
        self.frame1 = frame1(master=self)
        self.frame1.pack(pady=15)
        
        self.frame2 = frame2(master=self)
        self.frame2.pack()
        
    def showAbout(self):
        AboutWindow(self)

    def show_pro_w(self):
        ProtectWindow(self)


class frame1(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        try:
            logo_img = Image.open("photo1.png")
            self.logo = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(400, 200))
            self.logo_label = ctk.CTkLabel(self, image=self.logo, text="")
            self.logo_label.pack()
        except Exception as e:
            print(f"Logo error: {e}")


class frame2(ctk.CTkFrame):
    def __init__(self, master, width=200, height=200, **kwargs):
        super().__init__(master, width=width, height=height, **kwargs)
        self.mrg_btn = ctk.CTkButton(self, text="Merge", command=mergefunc)
        self.mrg_btn.pack(side="left", padx=2)
        
        # CONNECTED: Split button calls splitfunc directly now without needing a separate window class
        self.split_btn = ctk.CTkButton(self, text="Split", command=splitfunc)
        self.split_btn.pack(side="left", padx=2)
        
        self.protect_btn = ctk.CTkButton(self, text="Protect", command=master.show_pro_w)
        self.protect_btn.pack(side="left", padx=2)
        
        self.ptw_btn = ctk.CTkButton(self, text="Convert PDF To Word file",command=convert_pdf_to_word)
        self.ptw_btn.pack(side="left", padx=2)
        self.compress_btn = ctk.CTkButton(self, text="Compress",command=compressfunc)
        self.compress_btn.pack(side="left", padx=2)


if __name__ == "__main__":
    app = PdfApp()
    app.mainloop()
