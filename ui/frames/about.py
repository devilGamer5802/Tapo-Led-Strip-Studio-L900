import customtkinter as ctk
import webbrowser
import os
import threading
from PIL import Image, ImageOps
try:
    import urllib.request
    import io
except: pass
import version
from ui.theme.icons import Icons

class AboutFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, corner_radius=0, fg_color=self.app.theme["bg"])
        self.app = app
        self.assets_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
        self.images = {}
        self.build_ui()

    def build_ui(self):
        # We place widgets relative to center
        
        # Social Icons URLs 
        github_icon = "https://cdn-icons-png.flaticon.com/512/25/25231.png"
        linkedin_icon = "https://cdn-icons-png.flaticon.com/512/174/174857.png"
        leetcode_icon = "https://upload.wikimedia.org/wikipedia/commons/1/19/LeetCode_logo_black.png"
        
        # --- PROFILE ---
        try:
             # Try to load profile image
             img_path = os.path.join(self.assets_path, "image.jpg")
             if os.path.exists(img_path):
                 pil_img = Image.open(img_path)
                 from PIL import ImageDraw, ImageOps
                 size = (160, 160)
                 mask = Image.new('L', size, 0)
                 draw = ImageDraw.Draw(mask)
                 draw.ellipse((0, 0) + size, fill=255)
                 output = ImageOps.fit(pil_img, size, centering=(0.5, 0.5))
                 output.putalpha(mask)
                 profile_ctk = ctk.CTkImage(output, output, size=(160, 160))
                 self.images["profile"] = profile_ctk
                 profile_lbl = ctk.CTkLabel(self, text="", image=profile_ctk)
                 profile_lbl.place(relx=0.5, rely=0.20, anchor="n")
             else:
                 ctk.CTkLabel(self, text=Icons.USER, font=("Segoe UI", 100), text_color="#FFFFFF").place(relx=0.5, rely=0.20, anchor="n")
        except:
             ctk.CTkLabel(self, text=Icons.USER, font=("Segoe UI", 100), text_color="#FFFFFF").place(relx=0.5, rely=0.20, anchor="n")

        # Name & Handle
        ctk.CTkLabel(self, text="HARSH ANIL TUTI", font=("Segoe UI Display", 32, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.40, anchor="n")
        ctk.CTkLabel(self, text="@devilGamer5802", font=("Consolas", 14), text_color="#DDDDDD").place(relx=0.5, rely=0.45, anchor="n")

        # --- SOCIALS ---
        # Social Row Container-ish logic
        y_social = 0.52
        self.create_social_btn(self, "devilGamer5802", "https://github.com/devilGamer5802", 0.35, y_social, github_icon)
        self.create_social_btn(self, "harshaniltuti", "https://www.linkedin.com/in/harshaniltuti/", 0.50, y_social, linkedin_icon)
        self.create_social_btn(self, "CapsAI", "https://leetcode.com/u/CapsAI/", 0.65, y_social, leetcode_icon)

        # --- APP INFO & CREDITS ---
        ctk.CTkLabel(self, text=f"Version {version.VERSION} • Build {version.BUILD}", font=("Segoe UI", 12), text_color="#AAAAAA").place(relx=0.5, rely=0.65, anchor="n")

        ctk.CTkLabel(self, text="Special Thanks", font=("Segoe UI", 14, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.70, anchor="n")
        
        self.create_credit_btn(self, "Tapo Library", "Mihai Dinculescu", "https://github.com/mihai-dinculescu/tapo", 0.5, 0.75, github_icon)

    def create_social_btn(self, parent, name, url, relx, rely, icon_url):
        # GitHub colored button if name implies or generally white/hover
        # The user said "use github colored not black".
        # Assuming they mean the standard button shouldn't be black-on-black.
        # We use transparent generally. 
        
        btn = ctk.CTkButton(parent, text=name, fg_color="transparent", hover_color="#333333", width=120, height=50, font=("Segoe UI", 13), command=lambda: webbrowser.open(url))
        btn.place(relx=relx, rely=rely, anchor="n")
        
        # Async Icon Loader
        def load_icon():
            try:
                import urllib.request, io
                from PIL import ImageOps
                req = urllib.request.Request(icon_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req) as r:
                    data = r.read()
                pil_icon = Image.open(io.BytesIO(data))
                if pil_icon.mode != 'RGBA': pil_icon = pil_icon.convert('RGBA')
                # Invert if it's GitHub to make it white? 
                # User said "not black".
                if "github" in icon_url.lower() or "leetcode" in icon_url.lower():
                     # These icons are usually black. Invert them for dark bg.
                     r, g, b, a = pil_icon.split()
                     rgb_image = Image.merge('RGB', (r, g, b))
                     inverted_image = ImageOps.invert(rgb_image)
                     r2, g2, b2 = inverted_image.split()
                     pil_icon = Image.merge('RGBA', (r2, g2, b2, a))

                icon_img = ctk.CTkImage(pil_icon, pil_icon, size=(24, 24))
                
                def update():
                    if btn.winfo_exists():
                        btn.configure(image=icon_img, compound="top")
                        self.images[f"icon_{name}"] = icon_img
                self.after(0, update)
            except: pass
            
        threading.Thread(target=load_icon, daemon=True).start()

    def create_credit_btn(self, parent, title, author, url, relx, rely, icon_url):
         text = f"{title}\nby {author}"
         btn = ctk.CTkButton(parent, text=text, fg_color="transparent", hover_color="#333333", width=200, height=60, font=("Segoe UI", 12), command=lambda: webbrowser.open(url))
         btn.place(relx=relx, rely=rely, anchor="n")
         
         def load_icon():
            try:
                import urllib.request, io
                req = urllib.request.Request(icon_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req) as r:
                    data = r.read()
                pil_icon = Image.open(io.BytesIO(data))
                icon_img = ctk.CTkImage(pil_icon, pil_icon, size=(24, 24))
                
                def update():
                    if btn.winfo_exists():
                        btn.configure(image=icon_img, compound="left", anchor="w")
                        self.images[f"icon_{author}"] = icon_img
                self.after(0, update)
            except: pass
            
         threading.Thread(target=load_icon, daemon=True).start()
