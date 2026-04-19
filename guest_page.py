import flet as ft
import time
import asyncio
import logging
from ads_manager import get_ad_banner 
import db_manager 

# 🌟 OTP Email Service Import
try:
    from email_service import EmailVerificationService
    HAS_EMAIL_SERVICE = True
except ImportError:
    HAS_EMAIL_SERVICE = False
    logging.warning("email_service.py not found. Running login in bypass (testing) mode.")

class GuestPageUI(ft.Container):
    def __init__(self, page: ft.Page, on_login_success):
        super().__init__()
        self.main_page = page
        self.on_login_success = on_login_success
        self.expand = True
        
        # 🌟 COLOR CONSISTENCY
        self.theme = {
            "primary_blue": "#1768E0",
            "accent_yellow": "#FFD700",
            "neutral_white": "#F5F7F8",
            "clean_white": "#FFFFFF",
            "dark_gray": "#2C3E50",
            "price_red": "#E63946",
            "success_green": "#10B981",
            "badge_bg": "#00000080",
            "brand_black": "#1A1A1A",
            "border_gray": "#E0E0E0",
            "shadow_light": "#00000015",
            "shadow_dark": "#00000030"
        }
        
        if HAS_EMAIL_SERVICE:
            self.email_service = EmailVerificationService()
            
        self.all_ui_items = []
        
        # 🌟 SETUP PREMIUM LOGIN DIALOG
        self._setup_login_dialog()
        
        # 🌟 GRID FOR 100 ITEMS
        self.items_grid = ft.Row(
            wrap=True, 
            spacing=16, 
            run_spacing=16, 
            alignment=ft.MainAxisAlignment.CENTER
        )
        
        # 🌟 MAIN LAYOUT
        self.content = ft.Column([
            self._build_header(),
            ft.Container(
                content=get_ad_banner("Top Ad Banner"), 
                alignment=ft.Alignment(0,0), 
                padding=ft.padding.only(top=10, bottom=5)
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text("Explore Trending Items", size=24, weight="bold", color=self.theme["dark_gray"]),
                    ft.Container(height=10),
                    self.items_grid
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=ft.padding.symmetric(horizontal=30, vertical=10),
                expand=True
            ),
            ft.Container(
                content=get_ad_banner("Bottom Ad Banner"), 
                alignment=ft.Alignment(0,0), 
                padding=ft.padding.only(top=10, bottom=20)
            ),
        ], scroll=ft.ScrollMode.AUTO, expand=True, spacing=0)

    def did_mount(self):
        self.main_page.run_task(self._load_data_async)

    # ==========================================
    # 🌟 GUEST HEADER
    # ==========================================
    def _build_header(self):
        logo_section = ft.Row([
            ft.Row([
                ft.Container(content=ft.Text("ZIG", size=24, weight="bold", color=self.theme["brand_black"]), bgcolor=self.theme["accent_yellow"], padding=ft.padding.symmetric(horizontal=8, vertical=2), border_radius=5),
                ft.Container(content=ft.Text("ZAG", size=24, weight="bold", color=self.theme["clean_white"]), bgcolor=self.theme["primary_blue"], padding=ft.padding.symmetric(horizontal=8, vertical=2), border_radius=5)
            ], spacing=2),
            ft.Text("Buy Smart. Sell Fast.", size=13, color=self.theme["brand_black"], weight="bold")
        ], spacing=15)
        
        search_field = ft.TextField(
            hint_text="Search for cars, phones, jobs...", 
            prefix=ft.Container(content=ft.Text("🔍", size=16), padding=10),
            border_radius=30, border_color=self.theme["border_gray"], bgcolor=self.theme["clean_white"],
            color=self.theme["brand_black"], height=45, expand=True, 
            on_change=lambda _: self.open_login_dialog(), 
            on_submit=lambda _: self.open_login_dialog()
        )

        login_button = ft.ElevatedButton(
            content=ft.Text("Login / Register", weight="bold", color=self.theme["primary_blue"]), 
            bgcolor=self.theme["clean_white"],
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=20)),
            on_click=lambda _: self.open_login_dialog()
        )
        
        sell_button = ft.ElevatedButton(
            content=ft.Row([ft.Text("➕", size=14, color=self.theme["brand_black"]), ft.Text("SELL", size=13, weight="bold", color=self.theme["brand_black"])], spacing=4),
            bgcolor=self.theme["accent_yellow"], style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=30)), 
            on_click=lambda _: self.open_login_dialog() 
        )
        
        right_actions = ft.Row([login_button, sell_button], spacing=15)
        search_row = ft.Row([ft.Container(width=10), search_field, ft.Container(width=20)], expand=True)
        
        return ft.Container(
            bgcolor=self.theme["primary_blue"], height=75, padding=ft.padding.symmetric(horizontal=24, vertical=10),
            shadow=ft.BoxShadow(blur_radius=8, color=self.theme["shadow_light"], offset=ft.Offset(0, 2)),
            content=ft.Row([logo_section, search_row, right_actions], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        )

    # ==========================================
    # 🌟 DATA FETCHING (Max 100 Items)
    # ==========================================
    async def _load_data_async(self):
        try:
            data = await asyncio.to_thread(self.fetch_normalized_data)
            self.all_ui_items = data[:100] 
            self.items_grid.controls.clear()
            
            if not self.all_ui_items:
                self.items_grid.controls.append(ft.Text("No items found. Please check database.", color=self.theme["dark_gray"]))
            else:
                for item in self.all_ui_items:
                    self.items_grid.controls.append(self._create_guest_card(item))
            self.update()
        except Exception as e:
            logging.error(f"Guest Page Load Error: {e}")

    def fetch_normalized_data(self):
        try:
            raw_data = db_manager.export_all_listings()
            normalized = []
            for cat, items in raw_data.items():
                for row in items:
                    if cat == "Car": title = f"{row.get('brand', '')} {row.get('model', '')}"
                    elif cat == "Motorcycle": title = f"{row.get('make', '')} {row.get('model', '')}"
                    elif cat == "Job": title = f"{row.get('company_name', '')} - {row.get('position', '')}"
                    elif cat == "Name Card": title = f"{row.get('name', '')} - {row.get('profession', '')}"
                    else: title = row.get('item_name', 'Unknown')

                    actual_price = row.get("price")
                    if actual_price is None or actual_price == "" or actual_price == 0:
                        actual_price = row.get("selling_price", 0)
                        
                    actual_image = row.get("image")
                    if not actual_image:
                        actual_image = row.get("img_1")

                    normalized.append({
                        "token": row.get("token", ""),
                        "category": cat,
                        "title": title.strip().upper(),
                        "price": actual_price, 
                        "location": row.get("location", "Malaysia"),
                        "image": actual_image, 
                        "upload_date": row.get("upload_date", ""),
                        "posted": "Just now",
                        "year": row.get("mfg_year", row.get("year", "2022")),
                        "mileage": row.get("mileage", "N/A")
                    })
            normalized.sort(key=lambda x: str(x.get('upload_date', '')), reverse=True)
            return normalized
        except Exception as e:
            logging.error(f"Guest Data Fetch Error: {e}")
            return []

    # ==========================================
    # 🌟 GUEST CARD DESIGN
    # ==========================================
    def _create_guest_card(self, item):
        unique_id = item.get('token', str(time.time())) 
        fallback_img_url = f"https://picsum.photos/400/300?random={unique_id}"
        
        image_url = item.get('image') or fallback_img_url
        title = item.get('title', 'Item')
        
        raw_price = item.get('price', 0)
        try: 
            if isinstance(raw_price, str):
                price = float(raw_price.replace("RM", "").replace(",", "").strip())
            else:
                price = float(raw_price)
        except: 
            price = 0.0
            
        price_str = f"RM {price/1000:.1f}K" if price >= 1000 else f"RM {price:,.0f}"
        
        card_width = 165
        img_height = 115 

        error_fallback = ft.Container(content=ft.Text("📷 No Image", color="gray", weight="bold", size=12), alignment=ft.Alignment(0, 0), bgcolor="#E0E0E0", width=180, height=120)

        card = ft.Container(
            content=ft.Column([
                ft.Stack([
                    ft.Image(src=image_url, width=card_width, height=img_height, fit="cover", error_content=error_fallback),
                    ft.Container(content=ft.Text("🤍", size=14), bgcolor=self.theme["badge_bg"], padding=4, border_radius=20, top=6, right=6)
                ], width=card_width, height=img_height),
                
                ft.Container(
                    content=ft.Column([
                        ft.Text(title.upper(), size=11, weight="bold", color=self.theme["dark_gray"], max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(price_str, size=14, weight="bold", color=self.theme["price_red"]),
                        ft.Row([ft.Text("📍", size=9), ft.Text(item.get('location', 'Malaysia')[:12], size=9, color="#6B7280", weight="bold")], spacing=2),
                    ], spacing=4),
                    padding=ft.padding.all(8),
                ),
            ], spacing=0),
            width=card_width, bgcolor=self.theme["clean_white"], border_radius=10, clip_behavior=ft.ClipBehavior.ANTI_ALIAS, 
            shadow=ft.BoxShadow(blur_radius=6, color=self.theme["shadow_light"], offset=ft.Offset(0, 2)), 
            ink=True,
            on_click=lambda _: self.open_login_dialog() 
        )
        
        def on_hover(e):
            if e.data == "true":
                card.shadow = ft.BoxShadow(blur_radius=12, color=self.theme["shadow_dark"], offset=ft.Offset(0, 4))
                card.scale = 1.02
            else:
                card.shadow = ft.BoxShadow(blur_radius=6, color=self.theme["shadow_light"], offset=ft.Offset(0, 2))
                card.scale = 1.0
            card.update()
        card.on_hover = on_hover
        return card

    # ==========================================
    # 🌟 PREMIUM GLASSMORPHISM LOGIN SYSTEM
    # ==========================================
    def _setup_login_dialog(self):
        glass_bg = "#1AFFFFFF" 
        glass_border = ft.border.all(1, "#33FFFFFF") 

        zig_block = ft.Container(
            content=ft.Text("ZIG", size=26, weight="bold", color="#1A1A1A"),
            bgcolor="#D9FFD700", 
            padding=ft.padding.symmetric(horizontal=15, vertical=6),
            border_radius=6
        )
        zag_block = ft.Container(
            content=ft.Text("ZAG", size=26, weight="bold", color="white"),
            bgcolor="#D91E90FF", 
            padding=ft.padding.symmetric(horizontal=15, vertical=6),
            border_radius=6
        )

        self.login_email_field = ft.TextField(
            hint_text="Enter your email",
            prefix_icon="email", 
            color="white",
            hint_style=ft.TextStyle(color="#99FFFFFF"), 
            bgcolor=glass_bg,
            border_color="transparent",
            border_radius=12,
            width=320,
            height=50,
        )

        self.login_otp_field = ft.TextField(
            hint_text="Enter OTP (••••••)",
            prefix_icon="lock", 
            password=True,
            can_reveal_password=True,
            visible=False,
            color="white",
            hint_style=ft.TextStyle(color="#99FFFFFF"),
            bgcolor=glass_bg,
            border_color="transparent",
            border_radius=12,
            width=320,
            height=50,
        )

        self.login_action_btn = ft.ElevatedButton(
            content=ft.Text("Continue", weight="bold", color="#0D1B2A"),
            bgcolor="#FFD700",
            width=320,
            height=45,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
            on_click=self.handle_login_action
        )
        
        self.login_status_text = ft.Text("", color="red300", size=13, text_align=ft.TextAlign.CENTER)

        glass_card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([zig_block, zag_block], alignment=ft.MainAxisAlignment.CENTER, spacing=4),
                    ft.Container(height=10),
                    ft.Text("Login to your account", color="white", size=16, weight="w500"),
                    ft.Container(height=25),
                    self.login_email_field,
                    self.login_otp_field,
                    ft.Container(height=15),
                    self.login_action_btn,
                    self.login_status_text,
                    ft.TextButton("Close / Back", style=ft.ButtonStyle(color="white70"), on_click=lambda _: self.close_login_dialog())
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True
            ),
            width=420,
            padding=40,
            border_radius=20,
            bgcolor="#0DFFFFFF", 
            border=glass_border,
            blur=ft.Blur(25, 25),
            alignment=ft.Alignment(0, 0),
            shadow=ft.BoxShadow(blur_radius=30, color="#80000000", offset=ft.Offset(0, 10)) 
        )

        bg_wrapper = ft.Container(
            content=glass_card,
            alignment=ft.Alignment(0, 0),
            expand=True,
            gradient=ft.LinearGradient(
                begin=ft.Alignment(-1.0, -1.0), # 🌟 MASTER FIX: Top Left coordinate
                end=ft.Alignment(1.0, 1.0),     # 🌟 MASTER FIX: Bottom Right coordinate
                colors=["#0D1B2A", "#04080D"]
            )
        )

        self.glass_login_dialog = ft.AlertDialog(
            modal=True,
            content=bg_wrapper,
            content_padding=0,
            bgcolor="transparent",
            elevation=0
        )
        self.main_page.overlay.append(self.glass_login_dialog)

    def open_login_dialog(self):
        self.login_email_field.value = ""
        self.login_otp_field.value = ""
        self.login_otp_field.visible = False
        self.login_email_field.disabled = False
        self.login_action_btn.content.value = "Continue" 
        self.login_status_text.value = ""
        self.glass_login_dialog.open = True
        self.main_page.update()

    def close_login_dialog(self):
        self.glass_login_dialog.open = False
        self.main_page.update()

    def handle_login_action(self, e):
        email = self.login_email_field.value.strip()
        if not email:
            self.login_status_text.value = "⚠️ Please enter your email."
            self.login_status_text.color = "red300"
            self.main_page.update()
            return

        if self.login_action_btn.content.value == "Continue":
            if not HAS_EMAIL_SERVICE:
                self.login_status_text.value = "✅ OTP sent (BYPASS MODE - Use 123456)"
                self.login_status_text.color = "green300"
                self.login_email_field.disabled = True
                self.login_otp_field.visible = True
                self.login_action_btn.content.value = "Verify & Login"
                self.main_page.update()
                return

            self.login_action_btn.disabled = True
            self.login_status_text.value = "Sending OTP..."
            self.login_status_text.color = "white"
            self.main_page.update()

            success, msg = self.email_service.send_verification_email(email)
            self.login_action_btn.disabled = False
            
            if success:
                self.login_status_text.value = f"✅ OTP sent to {email}"
                self.login_status_text.color = "green300"
                self.login_email_field.disabled = True
                self.login_otp_field.visible = True
                self.login_action_btn.content.value = "Verify & Login"
            else:
                self.login_status_text.value = "⚠️ Error sending OTP."
                self.login_status_text.color = "red300"
            self.main_page.update()

        elif self.login_action_btn.content.value == "Verify & Login":
            otp = self.login_otp_field.value.strip()
            if not otp:
                self.login_status_text.value = "⚠️ Please enter the OTP."
                self.login_status_text.color = "red300"
                self.main_page.update()
                return

            is_valid = True
            if HAS_EMAIL_SERVICE:
                is_valid = self.email_service.verify_otp(email, otp)
                
            if is_valid or (not HAS_EMAIL_SERVICE and otp == "123456"): 
                self.login_status_text.value = "✅ Login Successful!"
                self.login_status_text.color = "green300"
                self.main_page.update()
                time.sleep(0.5)
                self.close_login_dialog()
                if self.on_login_success:
                    self.on_login_success(email) 
            else:
                self.login_status_text.value = "⚠️ Invalid OTP. Try again."
                self.login_status_text.color = "red300"
                self.main_page.update()