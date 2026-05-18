import tkinter as tk
from tkinter import ttk
import requests
from bs4 import BeautifulSoup
import random
import string
import io
from PIL import Image, ImageTk

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Prnt.sc Random Viewer")
        self.root.geometry("800x750")

        # Complete User-Agent to look like a real browser
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }

        self.btn = ttk.Button(root, text="Generate New Image", command=self.load_image)
        self.btn.pack(pady=15)

        self.img_label = tk.Label(root, text="No image loaded")
        self.img_label.pack(expand=True)

        self.status = tk.Label(root, text="Ready", fg="gray")
        self.status.pack(pady=10)

    def generate_id(self):
        letters = "".join(random.choice(string.ascii_lowercase) for _ in range(2))
        numbers = "".join(random.choice(string.digits) for _ in range(4))
        return letters + numbers

    def load_image(self):
        self.status.config(text="Looking for a valid image...", fg="blue")
        self.root.update()
        
        try:
            sc_id = self.generate_id()
            url = f"https://prnt.sc/{sc_id}"
            
            # 1. Request to the main page
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            img_tag = soup.find('img', {'class': 'screenshot-image'})
            
            if not img_tag or not img_tag.get('src'):
                # If there is no image, immediately try again with another ID
                self.load_image()
                return

            img_url = img_tag['src']
            if img_url.startswith('//'):
                img_url = 'https:' + img_url
            
            # Discard default "removed" image
            if "0_173a7b_211beed3" in img_url or "removed" in img_url:
                self.load_image()
                return

            # 2. Download the actual image
            img_resp = requests.get(img_url, headers=self.headers, timeout=10)
            
            # CRUCIAL CHECK: Verify that the content is an actual image
            if img_resp.status_code == 200 and 'image' in img_resp.headers.get('Content-Type', ''):
                image = Image.open(io.BytesIO(img_resp.content))
                
                # Resize
                image.thumbnail((750, 600))
                self.photo = ImageTk.PhotoImage(image)
                
                self.img_label.config(image=self.photo, text="")
                self.status.config(text=f"Viewing: {sc_id}", fg="green")
            else:
                # If the server's reply is not an image, try again
                self.load_image()

        except Exception as e:
            # If connection or identification fail, try again instead of crashing
            print(f"DEBUG - Skipped error: {e}")
            self.load_image()

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
