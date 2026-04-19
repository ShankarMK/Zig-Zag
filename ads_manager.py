import flet as ft
import os
import asyncio

class AdBanner(ft.Container):
    def __init__(self, ad_position="top"):
        super().__init__()
        self.ad_position = ad_position
        self.base_path = r"D:\Data Scrapping\image"
        
        # கம்பெனி முடிவு செய்யும் 5 விளம்பரப் படங்களின் பெயர்கள்
        self.ad_images = ["ad1.png", "ad2.jpg", "ad3.png", "ad4.jpg", "ad5.png"] 
        self.current_index = 0
        
        self.width = float('inf') 
        self.height = 135   # Slim height (was 200)
        self.bgcolor = "transparent"
        self.border_radius = 10
        
        self.margin = ft.margin.only(bottom=5, top=0) 
        
        self.image_control = ft.Image(
        src="", 
        height=135,          # slim height
        expand=True,        # full width stretch
        fit="cover",      # show full image without cropping
        border_radius=10,
    )  
        self._update_content()

    def get_current_image_path(self):
        if not self.ad_images: return ""
        return os.path.join(self.base_path, self.ad_images[self.current_index])

    def _update_content(self):
        current_img = self.get_current_image_path()
        if os.path.exists(current_img):
            self.image_control.src = current_img
            self.content = self.image_control
            self.border = None
        else:
            self.content = ft.Row(
                [ft.Text(f"Advertisement {self.current_index + 1} Loading...", size=16, weight="bold", color="gray")],
                alignment=ft.MainAxisAlignment.CENTER
            )
            self.border = ft.border.all(1, "#DDDDDD")

    def did_mount(self):
        self.running = True
        self.page.run_task(self.rotate_ads)

    def will_unmount(self):
        self.running = False

    async def rotate_ads(self, e=None):
        while self.running:
            await asyncio.sleep(30) 
            self.current_index = (self.current_index + 1) % len(self.ad_images) 
            self._update_content()
            try:
                self.update()
            except:
                pass 

def get_ad_banner(ad_position="top"):
    return AdBanner(ad_position)