import customtkinter as ctk
import os
import subprocess
import sys
import traceback
from tkinter import filedialog, messagebox
from PIL import Image, ImageOps
from plyer import filechooser

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class CollageMakerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Arpnova Collage Studio")
        self.geometry("1000x750")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.image_paths = []
        self.collage_image = None
        self.ctk_preview = None

        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)

        self.lbl_title = ctk.CTkLabel(self.sidebar, text="COLLAGE\nMASTER", font=ctk.CTkFont(family="Roboto", size=24, weight="bold"))
        self.lbl_title.grid(row=0, column=0, padx=20, pady=(30, 20))

        self.btn_add = ctk.CTkButton(self.sidebar, text="+ Add Images (Max 4)", command=self.select_images, height=40, font=ctk.CTkFont(size=13, weight="bold"))
        self.btn_add.grid(row=1, column=0, padx=20, pady=15)

        self.btn_create = ctk.CTkButton(self.sidebar, text="Generate Collage", command=self.create_collage, height=40, fg_color="#2CC985", hover_color="#229A65", text_color="white", font=ctk.CTkFont(size=13, weight="bold"))
        self.btn_create.grid(row=2, column=0, padx=20, pady=15)

        self.btn_save = ctk.CTkButton(self.sidebar, text="Save Image", command=self.save_image, state="disabled", height=40, fg_color="#3B8ED0", hover_color="#2A6F9E")
        self.btn_save.grid(row=3, column=0, padx=20, pady=15)

        self.lbl_status = ctk.CTkLabel(self.sidebar, text="Waiting for input...", text_color="gray70")
        self.lbl_status.grid(row=4, column=0, padx=20, pady=10)

        self.btn_close = ctk.CTkButton(self.sidebar, text="Exit", command=self.destroy, fg_color="transparent", border_width=1, border_color="gray50")
        self.btn_close.grid(row=6, column=0, padx=20, pady=30)

        self.preview_area = ctk.CTkFrame(self, fg_color="#1a1a1a", corner_radius=15)
        self.preview_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        self.lbl_preview = ctk.CTkLabel(self.preview_area, text="Import images to begin", font=ctk.CTkFont(size=18), text_color="gray50")
        self.lbl_preview.pack(expand=True, fill="both")

    def select_images(self):
        paths = []
        
        if sys.platform.startswith('linux'):
            try:
                cmd = [
                    'zenity', '--file-selection', '--multiple', 
                    '--separator=|', '--title=Select up to 4 Images',
                    '--file-filter=*.png *.jpg *.jpeg'
                ]
                result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                if result.returncode == 0:
                    raw_paths = result.stdout.strip().split('|')
                    paths = [p for p in raw_paths if p.strip()]
            except FileNotFoundError:
                pass

        if not paths:
            paths = filedialog.askopenfilenames(
                title="Select Images",
                filetypes=[("Images", "*.png;*.jpg;*.jpeg")]
            )

        if paths:
            if len(paths) > 4:
                messagebox.showwarning("Too many files", "You selected more than 4 images.\nOnly the first 4 will be used.")
                self.image_paths = list(paths)[:4]
            else:
                self.image_paths = list(paths)
            
            self.lbl_status.configure(text=f"{len(self.image_paths)} images loaded")
            self.lbl_preview.configure(text=f"Ready to merge {len(self.image_paths)} images...", image=None)
        
    def create_collage(self):
        if not self.image_paths:
            messagebox.showerror("No Images", "Please add images first.")
            return

        try:
            raw_images = []
            for p in self.image_paths:
                try:
                    img = Image.open(p).convert("RGB")
                    raw_images.append(img)
                except Exception as img_err:
                    print(f"Failed to load {p}: {img_err}")
            
            if not raw_images:
                messagebox.showerror("Error", "Could not load any selected images.")
                return

            if len(raw_images) < len(self.image_paths):
                messagebox.showwarning("Warning", f"Skipped {len(self.image_paths) - len(raw_images)} corrupt/unreadable images.")
            
            w, h = 1000, 1000
            pad = 15
            collage = Image.new("RGB", (w, h), (20, 20, 20))
            
            count = len(raw_images)
            
            if count == 1:
                img = ImageOps.fit(raw_images[0], (w - 2*pad, h - 2*pad))
                collage.paste(img, (pad, pad))
                
            elif count == 2:
                sw = (w - 3*pad) // 2
                sh = h - 2*pad
                for i, img in enumerate(raw_images):
                    img = ImageOps.fit(img, (sw, sh))
                    collage.paste(img, (pad + i*(sw+pad), pad))
                    
            elif count == 3:
                lw = (w - 3*pad) // 2
                lh = h - 2*pad
                img1 = ImageOps.fit(raw_images[0], (lw, lh))
                collage.paste(img1, (pad, pad))
                
                rw = lw
                rh = (h - 3*pad) // 2
                for i in range(1, 3):
                    img = ImageOps.fit(raw_images[i], (rw, rh))
                    collage.paste(img, (pad + lw + pad, pad + (i-1)*(rh+pad)))
                    
            elif count == 4:
                bw = (w - 3*pad) // 2
                bh = (h - 3*pad) // 2
                coords = [
                    (pad, pad), (pad + bw + pad, pad),
                    (pad, pad + bh + pad), (pad + bw + pad, pad + bh + pad)
                ]
                for i, img in enumerate(raw_images):
                    img = ImageOps.fit(img, (bw, bh))
                    collage.paste(img, coords[i])

            self.collage_image = collage
            
            preview_size = (600, 600)
            preview = ctk.CTkImage(light_image=collage, dark_image=collage, size=preview_size)
            
            self.lbl_preview.configure(image=preview, text="")
            self.ctk_preview = preview
            self.btn_save.configure(state="normal")
            self.lbl_status.configure(text="Collage generated!")
            
        except Exception as e:
            traceback.print_exc()
            messagebox.showerror("Error", str(e))

    def save_image(self):
        if self.collage_image:
            path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")]
            )
            if path:
                self.collage_image.save(path)
                self.lbl_status.configure(text="Saved successfully")

if __name__ == "__main__":
    app = CollageMakerApp()
    app.mainloop()