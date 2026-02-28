import customtkinter as ctk
import webbrowser
import os
import urllib.request
import io
import threading
from PIL import Image, ImageTk, ImageDraw, ImageOps
import version
from ui.theme.icons import Icons

class AboutFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.app = app
        self.assets_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
        self.images = {} # Keep references to prevent GC
        self.build_ui()

    def build_ui(self):
        # 1. Background Layer (Full Frame)
        self.bg_frame = ctk.CTkFrame(self, fg_color="black", corner_radius=0) 
        self.bg_frame.pack(fill="both", expand=True)

        # Place background label 
        self.bg_label = ctk.CTkLabel(self.bg_frame, text="")
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # 2. Content Overlay 
        # Crucial Fix: To see the image, we cannot use a sibling frame on top of the label 
        # because "transparent" in CTk just means "inherit parent color" (which is black).
        # We must place the content DIRECTLY inside the bg_frame (which has the label) 
        # or properly parenting.
        
        # Actually, transparency in CTk works if the widget is ON TOP of the thing it should show? 
        # No, "transparent" = parent's fg_color.
        # Since bg_frame is black, scroll_frame becomes black.
        # The bg_label is a sibling. Use place() on bg_label doesn't make it the "parent background".
        
        # FIX: We will not use a separate container frame for the content if we can avoid it, 
        # or we accept that we need to handle this differently.
        # Better approach: Make the label the "main" container if possible? No, label can't have children usually in CTk wrapper easily.
        
        # Let's try to just pack the items into bg_frame?
        # But we need to center them.
        
        # Let's use a "transparent" frame placed in the center?
        # If I place a frame with fg_color="transparent" inside bg_frame, it will be the color of bg_frame (black).
        # It will NOT show the sibling label.
        
        # The ONLY way to show an image background in Tkinter/CTk is to:
        # 1. Use a Canvas and draw the image, then create window items.
        # 2. Or, ensure the content widgets are directly on top of the label? 
        #    If I place a button on top of a label, does it show the label? Yes.
        #    So we should REMOVE the container frame and place widgets directly in bg_frame or use a frame that we don't expect to be transparent?
        
        # Let's try removing the container frame 'scroll_frame' and using 'bg_frame' as the parent for content widgets.
        # We can pack them into a frame that is centered? No, that frame will be opaque black.
        
        # Strategy:
        # Use a canvas for the background?
        # Or just place the widgets directly into a container that IS the image?
        # Ctk doesn't support Image as container background natively.
        
        # Workaround:
        # We will use 'bg_frame' as the parent for all content. 
        # But we need to center them. We can use a Frame with `fg_color=None` (if supported) 
        # or just Pack them into bg_frame with padding, but that won't center vertically easily.
        
        # Let's try standard tkinter Frame? It supports true transparency on Windows with -transparentcolor? No that's for whole window.
        
        # Let's go with: Place widgets directly on bg_frame. 
        # To center them, we might need a "ghost" frame or just use place/pack carefully.
        # Let's try packing into a frame that we force to be truly transparent? No such thing.
        
        # Let's simply PACK the content into a frame that is centered, but we lose the background image visibility behind that specific area.
        # BUT, the user wants to see the wallpaper.
        
        # Let's try this:
        # We will Create the content widgets and PLACE them relative to the center.
        # But we have many widgets (profile, name, social, credits).
        # Placing them all individually is messy.
        
        # What if we make the `bg_label` the parent?
        # In standard Tkinter, Label can have children. In CTk, it's a frame with a canvas/label.
        # Let's try passing `self.bg_frame` as parent, but relying on `bg_label` being behind them.
        # If we pack a frame `content_frame` into `bg_frame`, it covers the `bg_label`.
        
        # Wait, if we use `place` for `content_frame`, and `place` for `bg_label`.
        # `bg_label` is at z-index 0. `content_frame` is at z-index 1.
        # content_frame has fg_color="transparent".
        # In CustomTkinter, "transparent" means it takes the color of `master`.
        # `master` is `bg_frame` (black). So `content_frame` is black. It covers `bg_label`.
        
        # Solution:
        # We must NOT use a container frame for the content grouping if we want transparency over a sibling image.
        # We must add widgets directly to `self.bg_frame` and `pack` them if possible, or `place` them.
        # If we `pack` them in `bg_frame`, they will be efficiently layouted.
        # But `bg_label` is `place`d. `pack` and `place` can coexist if we are careful.
        # The `bg_label` is placed to fill.
        
        # So, we will use `self.bg_frame` as the parent for all content bits.
        # To center everything perfectly, we might need to use a single inner frame... which brings us back to square one.
        
        # OPTION B: Use the `bg_label` as the master? 
        # logic: ctk.CTkLabel is a frame.
        # Let's try passing `self.bg_label` as parent? 
        # CTkLabel might not support children well or layout managers inside it.
        
        # OPTION C: Make the bg_frame color matching the image? Impossible.
        
        # OPTION D: Stick to `bg_frame` as parent, but use `pack` with `expand=True` to center?
        # We need a container to hold them together centering vertically.
        
        # Let's assume the user is okay with the content being in a "box" if transparency fails? 
        # The user said "fix the wallpaper".
        
        # Let's try removing the container concept and just packing directly into bg_frame.
        
        # Create a container that is NOT a CTkFrame? NO.
        
        # Let's just pack everything into self.bg_frame.
        # We can use pack(pady=...) to push it down.
        # It won't be perfectly centered vertically if window resizes, but it will show the background.
        
        self.content_parent = self.bg_frame
        
        # Load background in a separate thread to not block UI
        threading.Thread(target=self.load_background, daemon=True).start()

        # Spacer
        ctk.CTkLabel(self.content_parent, text="", height=40).pack()

        # --- PROFILE (No Cards) ---
        self.load_profile_image(self.content_parent)

        ctk.CTkLabel(self.content_parent, text="HARSH ANIL TUTI", font=("Segoe UI Display", 32, "bold"), text_color="#FFFFFF").pack(pady=(10, 0))
        ctk.CTkLabel(self.content_parent, text="@devilGamer5802", font=("Consolas", 14), text_color="#DDDDDD").pack(pady=(5, 30))

        # --- SOCIALS (Minimal) ---
        # Social container needs to be transparent.
        # If we make it a frame inside bg_frame, it will be black.
        # We must avoid frames if possible, OR make the social buttons pack individually? No side-by-side.
        # Use a Frame for social container? 
        # If social_container is "transparent", it becomes black.
        
        # Is there ANY way?
        # Yes, standard tkinter Frame with background=""? No.
        
        # Okay, the only robust way to image background in CTk is setting it as the image of a Button or Label that contains everything?
        
        # Let's try the simple approach first: 
        # self.bg_label IS the container?
        # self.bg_label = ctk.CTkLabel(self.bg_frame, text="", image=self.bg_image)
        # self.bg_label.place(...)
        # widgets -> self.bg_label
        
        # Let's try to use self.bg_label as the parent for the content widgets.
        # Note: CTkLabel intercepts events? Maybe.
        
        self.scroll_frame = self.bg_frame # Fallback to using bg_frame directly as parent.
        
    def build_ui(self):
        # 1. Background Layer (Full Frame)
        self.bg_frame = ctk.CTkFrame(self, fg_color="black", corner_radius=0) 
        self.bg_frame.pack(fill="both", expand=True)

        # Place background label 
        self.bg_label = ctk.CTkLabel(self.bg_frame, text="")
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        
        # We will use bg_label as the parent for content?
        # If we do that, we need to make sure the label text is empty.
        
        # Let's try to use a Frame that is placed in center, but we know it will be black.
        # If we want it transparent...
        
        # WAIT! If I use `bg_color` argument in CTkFrame?
        # If I set `bg_color="transparent"` and `fg_color`="transparent"?
        # Docs say: "bg_color: Color behind the widget... if 'transparent' (default), the parent's fg_color is used."
        
        # So there is NO true transparency in CTk wrapper for frames over sibling images.
        
        # The trick is to put the image IN the frame as its background? CTkFrame doesn't support 'image'.
        
        # The trick is to use the `bg_label` as the parent for the widgets.
        # Let's try that. It's the most likely to work for transparency.
        
        # However, CTkLabel doesn't implement a geometry manager for children nicely usually?
        # It's a Frame inside.
        
        # Alternative: Just make the background specific to the social container? No.
        
        # Let's go with: `self.scroll_frame = self.bg_frame` (direct packing).
        # And for social container?
        # We will just pack them.
        # `social_container = ctk.CTkFrame(..., fg_color="transparent")` -> This will be black blocks.
        # To avoid black blocks, we can try to use standard Tkinter Frame for layout?
        # Standard Tkinter Frame with `bg=""`? No, `bg="systemTransparent"` (Mac) or matching color.
        
        # Okay, let's just create the widgets on `self.bg_label`.
        # This is risky but worth a shot.
        
        # 2. Content Overlay
        # We need to manually place widgets to avoid black background frames covering the image.
        
        # Load background in a separate thread first so it's ready
        threading.Thread(target=self.load_background, daemon=True).start()

        # Place spacer
        # ctk.CTkLabel(self.bg_frame, text="", height=40).place(relx=0.5, rely=0.05, anchor="n")
        
        # Social Icons URLs (Using high quality PNG icons from CDN)
        github_icon = "https://cdn-icons-png.flaticon.com/512/25/25231.png"
        linkedin_icon = "https://cdn-icons-png.flaticon.com/512/174/174857.png"
        leetcode_icon = "https://upload.wikimedia.org/wikipedia/commons/1/19/LeetCode_logo_black.png"

        # --- PROFILE (Manually Placed) ---
        self.profile_img_lbl = self.create_profile_label(self.bg_frame)
        self.profile_img_lbl.place(relx=0.5, rely=0.20, anchor="n")

        # Name & Handle
        ctk.CTkLabel(self.bg_frame, text="HARSH ANIL TUTI", font=("Segoe UI Display", 32, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.40, anchor="n")
        ctk.CTkLabel(self.bg_frame, text="@devilGamer5802", font=("Consolas", 14), text_color="#DDDDDD").place(relx=0.5, rely=0.45, anchor="n")

        # --- SOCIALS (Minimal) ---
        # Manually placing 3 buttons centered
        self.create_social_btn_placed(self.bg_frame, "devilGamer5802", "https://github.com/devilGamer5802", 0.35, 0.52, github_icon)
        self.create_social_btn_placed(self.bg_frame, "harshaniltuti", "https://www.linkedin.com/in/harshaniltuti/", 0.50, 0.52, linkedin_icon)
        self.create_social_btn_placed(self.bg_frame, "CapsAI", "https://leetcode.com/u/CapsAI/", 0.65, 0.52, leetcode_icon)

        # --- APP INFO & CREDITS ---
        ctk.CTkLabel(self.bg_frame, text=f"Version {version.VERSION} • Build {version.BUILD}", font=("Segoe UI", 12), text_color="#AAAAAA").place(relx=0.5, rely=0.65, anchor="n")

        # Credits
        ctk.CTkLabel(self.bg_frame, text="Special Thanks", font=("Segoe UI", 14, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.70, anchor="n")
        
        # API Owner Button with Icon
        self.create_credit_button_placed(self.bg_frame, "Tapo Library", "Mihai Dinculescu", "https://github.com/mihai-dinculescu/tapo", 0.5, 0.75, github_icon)

    def create_social_btn_placed(self, parent, name, url, relx, rely, icon_url):
        # Minimal button, transparent background
        btn = ctk.CTkButton(parent, text=f"{name}", fg_color="transparent", hover_color="#333333", width=120, height=50, font=("Segoe UI", 13), command=lambda: webbrowser.open(url))
        btn.place(relx=relx, rely=rely, anchor="n")
        
        def load_icon_task():
            pil_icon = self.fetch_image(icon_url)
            if pil_icon:
                try:
                    icon_img = ctk.CTkImage(light_image=pil_icon, dark_image=pil_icon, size=(20, 20))
                    self.after(0, lambda: btn.configure(image=icon_img, compound="top"))
                    self.images[f"social_{name}"] = icon_img
                except: pass
        if icon_url:
            threading.Thread(target=load_icon_task, daemon=True).start()

    def create_credit_button_placed(self, parent, title, author, url, relx, rely, icon_url):
         # Same as social but customized
         text = f"{title}\nby {author}"
         btn = ctk.CTkButton(parent, text=text, fg_color="transparent", hover_color="#333333", width=200, height=60, font=("Segoe UI", 12), command=lambda: webbrowser.open(url))
         btn.place(relx=relx, rely=rely, anchor="n")
         
         def load_icon_task():
            pil_icon = self.fetch_image(icon_url)
            if pil_icon:
                try:
                    icon_img = ctk.CTkImage(light_image=pil_icon, dark_image=pil_icon, size=(24, 24))
                    self.after(0, lambda: btn.configure(image=icon_img, compound="left", anchor="w"))
                    self.images[f"credit_{author}"] = icon_img
                except: pass
         if icon_url:
             threading.Thread(target=load_icon_task, daemon=True).start()

    def create_profile_label(self, parent):
        # Check local file first
        img_tries = [
            os.path.join(self.assets_path, "image.jpg"),
            "image.jpg"
        ]
        img_path = next((p for p in img_tries if os.path.exists(p)), None)
        
        if img_path:
            try:
                pil_img = Image.open(img_path)
                size = (160, 160)
                mask = Image.new('L', size, 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0) + size, fill=255)
                output = ImageOps.fit(pil_img, size, centering=(0.5, 0.5))
                output.putalpha(mask)
                profile_img = ctk.CTkImage(light_image=output, dark_image=output, size=size)
                # Keep ref
                self.images["profile"] = profile_img
                return ctk.CTkLabel(parent, text="", image=profile_img)
            except:
                 pass
        return ctk.CTkLabel(parent, text=Icons.USER, font=("Segoe UI", 100), text_color="#FFFFFF")

    def _ignored_legacy_funcs(self):
        # Placeholder to wrap old code if needed, but replaced entirely above
        pass
        linkedin_icon = "https://cdn-icons-png.flaticon.com/512/174/174857.png"
        leetcode_icon = "https://upload.wikimedia.org/wikipedia/commons/1/19/LeetCode_logo_black.png"

        self.create_social_minimal(social_container, 0, "devilGamer5802", "https://github.com/devilGamer5802", github_icon)
        self.create_social_minimal(social_container, 1, "harshaniltuti", "https://www.linkedin.com/in/harshaniltuti/", linkedin_icon)
        self.create_social_minimal(social_container, 2, "CapsAI", "https://leetcode.com/u/CapsAI/", leetcode_icon)

        # --- APP INFO & CREDITS ---
        ctk.CTkLabel(self.scroll_frame, text=f"Version {version.VERSION} • Build {version.BUILD}", font=("Segoe UI", 12), text_color="#AAAAAA").pack(pady=(40, 5))

        # Credits
        ctk.CTkLabel(self.scroll_frame, text="Special Thanks", font=("Segoe UI", 14, "bold"), text_color="#FFFFFF").pack(pady=(20, 10))
        
        # Old code removed manually to clean up duplicate declarations
        pass 
        
    def fetch_image(self, url):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                data = response.read()
            return Image.open(io.BytesIO(data))
        except Exception as e:
            print(f"Failed to fetch image from {url}: {e}")
            return None

    def load_background(self):
        try:
            # Local background image
            bg_path = os.path.join(self.assets_path, "about_us_bg.jpg")
            
            if not os.path.exists(bg_path):
                 self.after(0, lambda: self.bg_frame.configure(fg_color=["#f0f0f0", "#101010"]))
                 return
            
            pil_img = Image.open(bg_path)
            
            # Darken background slightly for contrast
            overlay = Image.new('RGBA', pil_img.size, (0, 0, 0, 160))
            pil_img = pil_img.convert('RGBA')
            pil_img = Image.alpha_composite(pil_img, overlay)

            def update_bg_size():
                 if not hasattr(self, 'bg_image') or not self.winfo_exists(): return
                 w = self.winfo_width()
                 h = self.winfo_height()
                 if w > 1 and h > 1:
                    self.bg_image.configure(size=(w, h))

            def update_bg():
                if not self.winfo_exists(): return
                try:
                    w = self.winfo_width()
                    h = self.winfo_height()
                    if w < 100: w = 1600
                    if h < 100: h = 900
                    
                    self.bg_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(w, h))
                    
                    # Set image to label
                    self.bg_label.configure(image=self.bg_image)
                    self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                    
                    # Ensure bg_label is at the bottom, but the scroll_frame might cover it
                    # if scroll_frame is not transparent.
                    # Workaround: Place bg_label inside the scroll_frame if transparency is not working,
                    # but user might want a parallax effect or static.
                    # For now, let's try pushing it to lower() again after config.
                    self.bg_label.lower() 
                    
                    # Store reference to prevent GC
                    self.images["bg"] = self.bg_image

                    # Bind resize event to update background size dynamically
                    self.bg_frame.bind("<Configure>", lambda e: self.after(100, update_bg_size))

                except Exception as e:
                    print(f"Error setting background: {e}")
            
            self.after(0, update_bg)

        except Exception as e:
            print(f"BG Load Error: {e}")

    def load_profile_image(self, parent):
        # Check local file first
        img_tries = [
            os.path.join(self.assets_path, "image.jpg"),
            "image.jpg"
        ]
        img_path = next((p for p in img_tries if os.path.exists(p)), None)

        if img_path:
            try:
                pil_img = Image.open(img_path)
                size = (160, 160)
                
                # Create rounded image mask
                mask = Image.new('L', size, 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0) + size, fill=255)
                
                output = ImageOps.fit(pil_img, size, centering=(0.5, 0.5))
                output.putalpha(mask)
                
                profile_img = ctk.CTkImage(light_image=output, dark_image=output, size=size)
                ctk.CTkLabel(parent, text="", image=profile_img).pack(pady=(30, 10))
            except:
                 ctk.CTkLabel(parent, text=Icons.USER, font=("Segoe UI", 100), text_color="#FFFFFF").pack(pady=(30, 10))
        else:
             ctk.CTkLabel(parent, text=Icons.USER, font=("Segoe UI", 100), text_color="#FFFFFF").pack(pady=(30, 10))

    def create_social_minimal(self, parent, col_index, name, url, icon_url):
        # Minimal button, transparent background
        btn = ctk.CTkButton(parent, text=f"{name}", fg_color="transparent", hover_color="#333333", width=120, height=80, font=("Segoe UI", 13), command=lambda: webbrowser.open(url))
        btn.grid(row=0, column=col_index, padx=10, sticky="ew")
        
        def load_icon_task():
            pil_icon = self.fetch_image(icon_url)
            if pil_icon:
                def update_btn():
                    if not self.winfo_exists(): return
                    try:
                        icon_img = ctk.CTkImage(light_image=pil_icon, dark_image=pil_icon, size=(32, 32))
                        self.images[f"{name}_icon"] = icon_img
                        btn.configure(image=icon_img, text=f"\n{name}", compound="top")
                    except Exception as e: pass
                self.after(0, update_btn)
                
        threading.Thread(target=load_icon_task, daemon=True).start()

    def create_credit_button(self, parent, title, name, url, icon_url):
        btn = ctk.CTkButton(parent, text=f"{title}\n{name}", fg_color="transparent", border_width=1, border_color="#555555", hover_color="#333333", height=60, font=("Segoe UI", 13), command=lambda: webbrowser.open(url))
        btn.pack(pady=10, padx=100, fill="x")

        def load_icon_task():
            pil_icon = self.fetch_image(icon_url)
            if pil_icon:
                def update_btn():
                    if not self.winfo_exists(): return
                    try:
                        icon_img = ctk.CTkImage(light_image=pil_icon, dark_image=pil_icon, size=(24, 24))
                        self.images[f"credit_{name}_icon"] = icon_img 
                        btn.configure(image=icon_img, compound="left", anchor="center")
                    except: pass
                self.after(0, update_btn)
        
        threading.Thread(target=load_icon_task, daemon=True).start()

    def add_stat_item(self, parent, label, value):
         pass # Removed as per "remove cards" request context imply simplification
