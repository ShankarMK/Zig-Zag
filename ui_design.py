import flet as ft
import webbrowser
import time
import threading
import asyncio
import logging
from ads_manager import get_ad_banner 
from profile_manager import get_name_card_box
import db_manager 

# 🌟 MODULAR IMPORTS
from ui_layout import build_dashboard_header, build_horizontal_navbar
from sell_manager import SellManagerMixin

# 🌟 Master's External Detail View Import
try:
    from item_detail_view import get_professional_detail_view
except ImportError:
    logging.error("Could not import get_professional_detail_view from item_detail_view.py")

logging.basicConfig(
    filename='app_errors.log', 
    level=logging.ERROR, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)

#try:
    #from email_service import EmailVerificationService
   # HAS_EMAIL_SERVICE = True
#except ImportError:
 #   HAS_EMAIL_SERVICE = False

class CarDashboardUI(ft.Container, SellManagerMixin):
    def __init__(self, *args, **kwargs):
        super().__init__()
        self.expand = True  
        
        if len(args) >= 2:
            self.main_page = args[0]
            self.main_app = args[1]
        else:
            self.main_page = kwargs.get('page')
            self.main_app = kwargs.get('parent')
            
       #self.user_email = kwargs.get('user_email', 'User')
        #self.action_callback = kwargs.get('action_callback')
        #if not self.action_callback and len(args) >= 3:
           # self.action_callback = args[2]
            
        self.theme = {
            "primary_blue": "#1768E0", "accent_yellow": "#FFD700", "neutral_white": "#F5F7F8",
            "clean_white": "#FFFFFF", "dark_gray": "#2C3E50", "price_red": "#E63946",
            "success_green": "#10B981", "hover_gray": "#F3F4F6", "brand_black": "#1A1A1A",
            "border_gray": "#E0E0E0", "shadow_light": "#00000015", "shadow_dark": "#00000030",
            "badge_bg": "#00000080"
        }
        
        #if HAS_EMAIL_SERVICE:
         #   self.email_service = EmailVerificationService()

        self.selected_item = None 
        self.expanded_category = "Vehicles & Parts" 
        self.search_history = ["Proton Saga", "iPhone 14", "Laptop"]
        self.selected_category = "Cars"
        self.current_carousel_index = 0

        # Sell Dialog Variables
        self.sell_category = None
        self.sell_user_type = None
        self.temp_selected_cat = None
        self.temp_selected_user_type = None
        self.is_registered_seller = False 
        
        self.saved_seller_profile = {"email": self.user_email, "name": "", "phone": "", "type": "Normal User"} 
        self.favourite_count = 0
        self.favourited_items = [] 
        self.current_external_form = None 
        
        # Dialogs Setup
        self.sell_dialog = ft.AlertDialog(modal=True, content=ft.Text(""), bgcolor=self.theme["clean_white"], shape=ft.RoundedRectangleBorder(radius=20), inset_padding=ft.padding.only(top=20, left=20, right=20, bottom=20))
        self.main_page.overlay.append(self.sell_dialog)
        self._setup_login_dialog() 
        
        self.all_ui_items = []
        self.filtered_ui_items = []

        self.all_categories = {
            "Vehicles & Parts": {"image": r"D:\Data Scrapping\image\car.png", "icon": "", "subs": ["🚘 Cars", "🏍️ Motorcycles", "⚙️ Spare Parts"]},
            "Laptop & Gadgets": {"image": r"D:\Data Scrapping\image\laptop.ico", "icon": "", "subs": ["📱 Mobile & Accessories", "💻 Laptops & Computers", "📺 Home Appliances", "📷 Cameras & Accessories"]},
            "Home & Living": {"image": r"D:\Data Scrapping\image\home.ico", "icon": "", "subs": ["🪑 Furniture", "🍳 Kitchenware", "🖼️ Home Decor"]},
            "Fashion & Beauty": {"image": r"D:\Data Scrapping\image\Fashion.ico", "icon": "", "subs": ["👕 Clothing", "👟 Footwear", "⌚ Watches & Jewelry", "💄 Health & Beauty"]},
            "Machinery & Tools": {"image": r"D:\Data Scrapping\image\Machinery1.ico", "icon": "⚙️", "subs": ["🪛 Electric Screwdrivers", "🕳️ Drilling Machines", "🗜️ Grinders", "🪚 Electric Saws", "⚡ Generators", "💨 Air Compressors", "🔥 Welding Machines", "🛒 Wheelbarrows", "📦 Others"]},
            "Garden & Tools": {"image": r"D:\Data Scrapping\image\garden.ico", "icon": "🪴", "subs": ["🌸 Flowering Plants", "🪴 Indoor Plants", "🌱 Seeds", "🌿 Natural/Artificial Grass", "⛏️ Spades & Hoe", "🚿 Water Hoses & Sprayers", "✂️ Pruning Shears", "🚜 Lawn Mowers", "📦 Others"]},
            "Kids & Education": {"image": r"D:\Data Scrapping\image\kids.ico", "icon": "", "subs": ["🧸 Toys", "🍼 Baby Gear", "📚 Books & Stationery"]},
            "Sports & Hobbies ": {"image": r"D:\Data Scrapping\image\sports.ico", "icon": "", "subs": ["⚽ Sports Equipment", "🎸 Musical Instruments", "🎮 Gaming"]},
            "Pet Accessories": {"image": r"D:\Data Scrapping\image\pets.ico", "icon": "", "subs": ["📿 Accessories & Care", "🥩 Pet Food", "📦 Others"]},
            "Jobs & Services": {"image": r"D:\Data Scrapping\image\job.ico", "icon": "", "subs": ["🏢 Full-time Jobs", "⏳ Part-time Jobs", "🧹 Home Services"]},
            "Others": {"image": "", "icon": "📦", "subs": ["🛠️ Tools"]}
        }

        self.car_carousel_row = ft.Row(spacing=16, scroll=ft.ScrollMode.HIDDEN)
        self.bike_carousel_row = ft.Row(spacing=16, scroll=ft.ScrollMode.HIDDEN)
        self.carousel_running = True
        self.carousel_task = None
        self.current_view = "home"
        self.current_detail_item = None
        self.jobs_sidebar_container = ft.Container() 

        self.content = self.create_ui()

    def did_mount(self):
        self.load_initial_data()
        self.start_carousel()

    def will_unmount(self):
        self.stop_carousel()

    # ==========================================
    # 🌟 BRIDGE FUNCTIONS & ALERTS
    # ==========================================
    def show_error_message(self, message):
        if hasattr(self, 'main_page') and self.main_page:
            self.main_page.snack_bar = ft.SnackBar(content=ft.Text(message, color="white", weight="bold"), bgcolor=self.theme["price_red"])
            self.main_page.snack_bar.open = True
            self.main_page.update()

    def show_success_message(self, message):
        if hasattr(self, 'main_page') and self.main_page:
            self.main_page.snack_bar = ft.SnackBar(content=ft.Text(message, color="white", weight="bold"), bgcolor=self.theme["success_green"])
            self.main_page.snack_bar.open = True
            self.main_page.update()

    def open_admin_safe(self):
        if hasattr(self.main_app, 'open_admin'): self.main_app.open_admin()

    def handle_logout(self):
        try:
            self.user_email = "User"
            self.is_registered_seller = False
            self.saved_seller_profile = {"email": "User", "name": "", "phone": "", "type": "Normal User"}
            self.show_success_message("Logging out... See you soon! 👋")
            if hasattr(self.main_app, 'handle_logout_callback'):
                self.main_app.handle_logout_callback()
            else:
                self.main_page.go("/") 
        except Exception as e:
            logging.error(f"Logout Error: {e}")
            self.show_error_message("⚠️ Error during logout.")

    # ==========================================
    # 🌟 DATA FETCHING
    # ==========================================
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
                    
                    actual_price = row.get("price") or row.get("selling_price", 0)
                    actual_image = row.get("image") or row.get("img_1")

                    normalized.append({
                        "token": row.get("token", ""), "category": cat, "title": title.strip().upper(),
                        "price": actual_price, "location": row.get("location", "Malaysia"),
                        "image": actual_image, "upload_date": row.get("upload_date", ""), "posted": "Just now",
                        "year": row.get("mfg_year", row.get("year", "2022")), "mileage": row.get("mileage", "N/A"),
                        "description": row.get("description", "No description available."),
                        "seller": row.get("seller_name", "Unknown"), 
                        "emoji": "🚗" if cat == "Car" else "🏍️" if cat == "Motorcycle" else "💼" if cat == "Job" else "📦",
                        "raw_data": row
                    })
            normalized.sort(key=lambda x: str(x.get('upload_date', '')), reverse=True)
            return normalized
        except Exception as e:
            return []

    def load_initial_data(self):
        if hasattr(self, 'scrollable_frame'):
            self.scrollable_frame.controls.clear()
            self.scrollable_frame.controls.append(ft.Container(content=ft.ProgressRing(color=self.theme["primary_blue"]), alignment=ft.Alignment(0, 0), padding=100))
            self.scrollable_frame.update()
        if hasattr(self, 'main_page') and self.main_page: self.main_page.run_task(self._load_data_async)

    async def _load_data_async(self):
        try:
            data = await asyncio.to_thread(self.fetch_normalized_data)
            self.all_ui_items = data
            self.filtered_ui_items = self.all_ui_items[:]
            self.update_real_jobs_sidebar() 
            self.jobs_sidebar_container.update() # 🌟 FIX: Jobs immediately show up
            self.refresh_display()
        except Exception as e: 
            pass

    # ==========================================
    # 🌟 JOBS SIDEBAR
    # ==========================================
    def update_real_jobs_sidebar(self):
        jobs_list = [item for item in self.all_ui_items if item.get("category") == "Job"]
        latest_jobs = jobs_list[:10] 

        bg_dark = "#1E222A"; card_bg = "#2D3748"; text_main = "#FFFFFF"; text_muted = "#9CA3AF"
        accent = self.theme["accent_yellow"]

        header = ft.Container(
            content=ft.Column([
                ft.Text("Latest Jobs / Pekerjaan Terkini", weight="bold", size=14, color=accent),
                ft.Container(height=2, width=50, bgcolor=accent, border_radius=1)
            ], spacing=4),
            padding=ft.padding.only(left=15, top=15, bottom=10, right=15),
            bgcolor=bg_dark, width=300, border_radius=ft.border_radius.only(top_left=12, top_right=12)
        )

        job_controls = []
        if not latest_jobs:
            job_controls.append(ft.Container(content=ft.Text("No jobs available right now.", size=12, color=text_muted, italic=True), padding=15))
        else:
            for job in latest_jobs:
                job_title = job.get("title", "Unknown Job")
                position = str(job_title.split(" - ")[-1] if " - " in job_title else job_title).strip()
                raw_db = job.get("raw_data", {})
                company = str(raw_db.get("company_name", job.get("company_name", ""))).strip()
                location = raw_db.get("state", job.get("location", "Malaysia"))
                job_type = raw_db.get("job_type", job.get("job_type", "Full Time"))
                posted_val = job.get("posted", "Just now")

                display_title = f"{company.upper()} - {position.upper()}" if company else position.upper()
                
                line_1 = ft.Row([
                    ft.Text(display_title, size=12, weight="bold", color=text_main, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, expand=True),
                    ft.Text(f"{job_type}", size=11, color=text_muted),
                    ft.Text(f"📍 {location[:15]}", size=11, color=text_muted),
                ], spacing=10, alignment=ft.MainAxisAlignment.START)

                active_status = ft.Row([
                    ft.Text("🟢 Active", size=10, color=self.theme["success_green"], weight="bold"),
                    ft.Text(f"• {posted_val}", size=10, color=text_muted)
                ], spacing=4)

                view_link = ft.Text("View Details ➔", size=10, weight="bold", color=accent)
                line_2 = ft.Row([active_status, ft.Container(expand=True), view_link], spacing=0, alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

                job_item = ft.Container(
                    content=ft.Column([line_1, line_2], spacing=6),
                    bgcolor=card_bg, padding=ft.padding.all(12), border_radius=8,
                    margin=ft.margin.only(left=15, right=15, bottom=10), border=ft.border.all(1, "transparent"),
                    ink=True, on_click=lambda e, j=job: self.show_detail_view(j) 
                )
                def on_hover(e, control=job_item):
                    control.border = ft.border.all(1, accent if e.data == "true" else "transparent")
                    control.shadow = ft.BoxShadow(blur_radius=6, color=f"{accent}40" if e.data == "true" else "transparent", offset=ft.Offset(0, 2))
                    control.update()
                job_item.on_hover = on_hover
                job_controls.append(job_item)

        list_container = ft.Container(
            content=ft.Column(job_controls, spacing=0, scroll=ft.ScrollMode.AUTO),
            bgcolor=bg_dark, padding=ft.padding.only(bottom=10, top=5),
            border_radius=ft.border_radius.only(bottom_left=12, bottom_right=12),
            width=300, height=400 
        )

        self.jobs_sidebar_container.content = ft.Container(
            content=ft.Column([header, list_container], spacing=0),
            border_radius=12, width=300, shadow=ft.BoxShadow(blur_radius=10, color=self.theme["shadow_dark"], offset=ft.Offset(0, 4))
        )

    # ==========================================
    # 🌟 CAROUSEL LOGIC
    # ==========================================
    async def _rotate_carousel_async(self):
        while self.carousel_running:
            await asyncio.sleep(15)
            try:
                if self.page and hasattr(self, 'car_carousel_row') and len(self.car_carousel_row.controls) > 3:
                    first_car = self.car_carousel_row.controls.pop(0)
                    self.car_carousel_row.controls.append(first_car)
                    self.car_carousel_row.update()
                
                if self.page and hasattr(self, 'bike_carousel_row') and len(self.bike_carousel_row.controls) > 3:
                    first_bike = self.bike_carousel_row.controls.pop(0)
                    self.bike_carousel_row.controls.append(first_bike)
                    self.bike_carousel_row.update()
            except Exception as e:
                pass

    def start_carousel(self):
        if self.page and not self.carousel_task:
            self.carousel_running = True
            self.carousel_task = self.page.run_task(self._rotate_carousel_async)

    def stop_carousel(self):
        self.carousel_running = False
        self.carousel_task = None

    def go_to_cars_page(self, e=None): self.select_sub_category("Vehicles & Parts", "🚘 Cars")
    def go_to_bikes_page(self, e=None): self.select_sub_category("Vehicles & Parts", "🏍️ Motorcycles")

    # ==========================================
    # 🌟 LOGIN DIALOG
    # ==========================================
    def _setup_login_dialog(self):
        glass_bg = "#1AFFFFFF" 
        glass_border = ft.border.all(1, "#33FFFFFF") 

        zig_block = ft.Container(content=ft.Text("ZIG", size=26, weight="bold", color="#1A1A1A"), bgcolor="#D9FFD700", padding=ft.padding.symmetric(horizontal=15, vertical=6), border_radius=6)
        zag_block = ft.Container(content=ft.Text("ZAG", size=26, weight="bold", color="white"), bgcolor="#D91E90FF", padding=ft.padding.symmetric(horizontal=15, vertical=6), border_radius=6)

        self.login_email_field = ft.TextField(hint_text="Enter your email", prefix_icon="email", color="white", hint_style=ft.TextStyle(color="#99FFFFFF"), bgcolor=glass_bg, border_color="transparent", border_radius=12, width=320, height=50)
        self.login_otp_field = ft.TextField(hint_text="Enter OTP (••••••)", prefix_icon="lock", password=True, can_reveal_password=True, visible=False, color="white", hint_style=ft.TextStyle(color="#99FFFFFF"), bgcolor=glass_bg, border_color="transparent", border_radius=12, width=320, height=50)

        self.login_action_btn = ft.ElevatedButton(
            content=ft.Text("Continue", weight="bold", color="#0D1B2A"),
            bgcolor="#FFD700", width=320, height=45,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
            on_click=self.handle_login_action
        )
        
        self.login_status_text = ft.Text("", color="red300", size=13, text_align=ft.TextAlign.CENTER)

        glass_card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([zig_block, zag_block], alignment=ft.MainAxisAlignment.CENTER, spacing=4), ft.Container(height=10),
                    ft.Text("Login to your account", color="white", size=16, weight="w500"), ft.Container(height=25),
                    self.login_email_field, self.login_otp_field, ft.Container(height=15), self.login_action_btn, self.login_status_text,
                    ft.TextButton("Close / Back", style=ft.ButtonStyle(color="white70"), on_click=lambda _: self.close_login_dialog())
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True
            ),
            width=420, padding=40, border_radius=20, bgcolor="#0DFFFFFF", border=glass_border, blur=ft.Blur(25, 25), alignment=ft.Alignment(0, 0), shadow=ft.BoxShadow(blur_radius=30, color="#80000000", offset=ft.Offset(0, 10)) 
        )

        bg_wrapper = ft.Container(
            content=glass_card, alignment=ft.Alignment(0, 0), expand=True,
            gradient=ft.LinearGradient(begin=ft.Alignment(-1.0, -1.0), end=ft.Alignment(1.0, 1.0), colors=["#0D1B2A", "#04080D"])
        )

        self.glass_login_dialog = ft.AlertDialog(modal=True, content=bg_wrapper, content_padding=0, bgcolor="transparent", elevation=0)

    def open_login_dialog(self, pending_action=None, pending_item=None):
        self.login_email_field.value = ""; self.login_otp_field.value = ""; self.login_otp_field.visible = False; self.login_email_field.disabled = False
        self.login_action_btn.content.value = "Continue" 
        self.login_status_text.value = ""
        self.glass_login_dialog.open = True
        self.main_page.update()

    def handle_login_action(self, e):
        email = self.login_email_field.value.strip()
        if not email:
            self.login_status_text.value = "⚠️ Please enter your email."; self.login_status_text.color = "red300"
            self.main_page.update(); return

       # if self.login_action_btn.content.value == "Continue":
           # if not HAS_EMAIL_SERVICE:
                #self.login_status_text.value = "✅ OTP sent (BYPASS MODE)"; self.login_status_text.color = "green300"
                #self.login_email_field.disabled = True; self.login_otp_field.visible = True; self.login_action_btn.content.value = "Verify & Login"
                #self.main_page.update(); return

            self.login_action_btn.disabled = True; self.login_status_text.value = "Sending OTP..."; self.login_status_text.color = "white"
            self.main_page.update()

            success, msg = self.email_service.send_verification_email(email)
            self.login_action_btn.disabled = False
            
            if success:
                self.login_status_text.value = f"✅ OTP sent to {email}"; self.login_status_text.color = "green300"
                self.login_email_field.disabled = True; self.login_otp_field.visible = True; self.login_action_btn.content.value = "Verify & Login"
            else:
                self.login_status_text.value = "⚠️ Error sending OTP."; self.login_status_text.color = "red300"
            self.main_page.update()

        elif self.login_action_btn.content.value == "Verify & Login":
            otp = self.login_otp_field.value.strip()
            is_valid = True if not HAS_EMAIL_SERVICE and otp == "123456" else (self.email_service.verify_otp(email, otp) if HAS_EMAIL_SERVICE else False)
            if is_valid:
                self.login_status_text.value = "✅ Login Successful!"; self.login_status_text.color = "green300"
                self.main_page.update(); time.sleep(0.5); self.close_login_dialog()
            else:
                self.login_status_text.value = "⚠️ Invalid OTP."; self.login_status_text.color = "red300"
                self.main_page.update()

    def close_login_dialog(self):
        self.glass_login_dialog.open = False
        self.main_page.update()

    # ==========================================
    # 🌟 UI INTERACTIONS
    # ==========================================
    def show_favourites(self, e):
        self.filtered_ui_items = self.favourited_items[:]
        self.refresh_display()
        self.show_success_message(f"Showing {len(self.favourited_items)} Favourited Items! ❤️")

    def update_header_fav_button(self):
        if hasattr(self, 'header_fav_button'):
            if self.favourite_count > 0:
                self.header_fav_button.content.value = "❤️" 
            else:
                self.header_fav_button.content.value = "🤍" 
            self.header_fav_button.update()

    def handle_realtime_search(self): 
        self.refresh_display()

    def select_sub_category(self, cat_name, sub):
        clean_sub = sub.split(" ", 1)[1] if " " in sub else sub
        self.filtered_ui_items = [item for item in self.all_ui_items if clean_sub.lower() in item.get('category', '').lower() or cat_name.lower() in item.get('category', '').lower()]
        self.refresh_display()

    def go_home(self, e):
        self.current_view = "home"
        self.current_detail_item = None
        if hasattr(self, 'search_field'):
            self.search_field.value = ""
        self.load_initial_data()

    def create_ui(self):
        header = build_dashboard_header(self)
        navbar = build_horizontal_navbar(self)
        
        self.sticky_top_ad = get_ad_banner("Top Ad Banner")
        self.scrollable_frame = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=16)
        
        left_panel = ft.Container(
            content=ft.Column([self.sticky_top_ad, ft.Container(expand=True, padding=ft.padding.only(top=0, left=10, right=10, bottom=10), content=self.scrollable_frame)], expand=True, spacing=0), 
            expand=True
        )
        right_panel = ft.Container(
            content=ft.Column([get_name_card_box(self.theme["primary_blue"], self.theme["accent_yellow"]), self.jobs_sidebar_container], expand=True, spacing=15), 
            width=300, padding=ft.padding.only(right=10, top=10)
        )
        
        return ft.Container(
            expand=True, bgcolor=self.theme["neutral_white"], 
            content=ft.Column([header, navbar, ft.Row([left_panel, right_panel], expand=True, vertical_alignment=ft.CrossAxisAlignment.START)], expand=True, spacing=10)
        )

    def refresh_display(self):
        if self.current_view == "detail" and self.current_detail_item:
            self.show_detail_view(self.current_detail_item)
            return
        self.show_home_view()

    def show_home_view(self):
        if hasattr(self, 'sticky_top_ad'):
            self.sticky_top_ad.visible = True
            self.sticky_top_ad.update()

        query = ""
        # 🌟 FIX: The Search error fix (Direct call instead of faulty loop)
        if hasattr(self, 'search_field') and self.search_field.value:
            query = self.search_field.value.strip().lower()
        
        if query:
            filtered = [item for item in self.all_ui_items 
                        if query in item.get('title', '').lower() or 
                           query in item.get('category', '').lower() or 
                           query in item.get('location', '').lower() or
                           query in str(item.get('description', '')).lower() or
                           query in str(item.get('year', '')).lower()]
        else:
            filtered = self.filtered_ui_items[:]

        main_feed_items = [item for item in filtered if item.get('category') not in ["Job", "Name Card"]]
        
        self.scrollable_frame.controls.clear()
        if not main_feed_items:
            self.scrollable_frame.controls.append(
                ft.Container(content=ft.Column([ft.Text("🔍", size=48), ft.Text("No Items Found", size=20, weight="bold", color=self.theme["dark_gray"])], horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=100, alignment=ft.Alignment(0, 0))
            )
        else:
            grouped = {}
            for item in main_feed_items:
                cat = str(item.get('category', "Others")).strip() or "Others"
                if cat not in grouped: grouped[cat] = []
                grouped[cat].append(item)
            
            for title, items in grouped.items():
                if "car" in title.lower():
                    self.car_carousel_row.controls.clear()
                    for item in items[::-1][:10]: 
                        self.car_carousel_row.controls.append(self._create_modern_card(item, "car"))
                    self.scrollable_frame.controls.append(self._build_modern_carousel(self.car_carousel_row, f"🔥 {title.upper()}", True))
                elif "bike" in title.lower() or "motorcycle" in title.lower():
                    self.bike_carousel_row.controls.clear()
                    for item in items[::-1][:10]: 
                        self.bike_carousel_row.controls.append(self._create_modern_card(item, "bike"))
                    self.scrollable_frame.controls.append(self._build_modern_carousel(self.bike_carousel_row, f"🔥 {title.upper()}", False))
                else:
                    self.scrollable_frame.controls.append(
                        ft.Container(
                            content=ft.Column([
                                ft.Row([ft.Text(title.upper(), size=18, weight="bold", color=self.theme["dark_gray"]), ft.Container(expand=True), ft.TextButton("View All", style=ft.ButtonStyle(color=self.theme["primary_blue"]))]),
                                ft.Row([self._create_modern_card(item, "other") for item in items[::-1][:6]], wrap=True, spacing=16, run_spacing=16, alignment=ft.MainAxisAlignment.START)
                            ], spacing=12),
                            padding=16, bgcolor=self.theme["clean_white"], border_radius=12, margin=ft.margin.only(bottom=16)
                        )
                    )
        self.scrollable_frame.controls.append(get_ad_banner("bottom"))
        self.scrollable_frame.update()

    # ========== 🌟 PRODUCT CARDS ==========
    def _create_modern_card(self, item, card_type="other"):
        unique_id = item.get('token', str(time.time())) 
        fallback_img_url = f"https://picsum.photos/400/300?random={unique_id}"
        
        image_url = item.get('image') or item.get('img_1') or fallback_img_url
        title = item.get('title') or item.get('item_name') or item.get('brand', '') + ' ' + item.get('model', '') or "Item"
        
        raw_price = item.get('price', 0)
        try: 
            if isinstance(raw_price, str):
                clean_price = raw_price.replace("RM", "").replace("rm", "").replace(",", "").replace(" ", "").strip()
                price = float(clean_price)
            else:
                price = float(raw_price)
        except: 
            price = 0.0
            
        location = item.get('location', 'Malaysia')
        posted_time = item.get('posted', 'Just now')
        safe_year = str(item.get('year', '2022'))
        mileage = str(item.get('mileage', 'N/A'))
        
        price_str = f"RM {price/1000:.1f}K" if price >= 1000 else f"RM {price:,.0f}"
        
        img_height = 115 
        card_width = 165

        error_fallback = ft.Container(content=ft.Text("📷 No Image", color="gray", weight="bold", size=12), alignment=ft.Alignment(0, 0), bgcolor="#E0E0E0", width=180, height=120)

        is_fav = item in self.favourited_items
        fav_icon = ft.Text("❤️" if is_fav else "🤍", size=14)
        
        fav_icon_container = ft.Container(
            content=fav_icon, bgcolor=self.theme["badge_bg"], padding=4, border_radius=20, top=6, right=6, ink=True,
            on_click=lambda e, f=fav_icon, i=item: self.toggle_favorite_card(e, f, i)
        )
        
        card = ft.Container(
            content=ft.Column([
                ft.Stack([
                    ft.Image(src=image_url, width=card_width, height=img_height, fit="cover", error_content=error_fallback),
                    ft.Container(content=ft.Text(f"🕒 {posted_time}", size=8, color=self.theme["clean_white"], weight="bold"), bgcolor=self.theme["badge_bg"], padding=ft.padding.symmetric(horizontal=4, vertical=2), border_radius=4, top=6, left=6),
                    fav_icon_container,
                ], width=card_width, height=img_height),
                
                ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Text(title.upper(), size=11, weight="bold", color=self.theme["dark_gray"], max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, expand=True),
                            ft.Container(content=ft.Text(safe_year, size=8, weight="bold", color="white"), bgcolor=self.theme["primary_blue"], padding=ft.padding.symmetric(horizontal=3, vertical=2), border_radius=3)
                        ]),
                        ft.Text(price_str, size=14, weight="bold", color=self.theme["price_red"]),
                        ft.Row([ft.Text("📍", size=9), ft.Text(location[:12], size=9, color="#6B7280", weight="bold"), ft.Container(expand=True), ft.Text("⚙️", size=9), ft.Text(f"{mileage} km", size=9, color="#6B7280", weight="bold")], spacing=2),
                        ft.Row([ft.Text("✅", size=9), ft.Text("Verified", size=9, color=self.theme["success_green"], weight="bold"), ft.Container(expand=True), ft.Text("⭐", size=9), ft.Text("4.8", size=9, color="#6B7280", weight="bold")], spacing=2),
                    ], spacing=4),
                    padding=ft.padding.all(8),
                ),
            ], spacing=0),
            width=card_width, bgcolor=self.theme["clean_white"], border_radius=10, clip_behavior=ft.ClipBehavior.ANTI_ALIAS, 
            shadow=ft.BoxShadow(blur_radius=6, color=self.theme["shadow_light"], offset=ft.Offset(0, 2)), ink=True,
            on_click=lambda e, i=item: self.show_detail_view(i)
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

    def toggle_favorite_card(self, e, fav_text, item):
        if fav_text.value == "🤍":
            fav_text.value = "❤️"
            self.favourite_count += 1
            if item not in self.favourited_items: self.favourited_items.append(item)
        else:
            fav_text.value = "🤍"
            self.favourite_count -= 1
            if item in self.favourited_items: self.favourited_items.remove(item)
                
        fav_text.update()
        self.update_header_fav_button()

    def _build_modern_carousel(self, carousel_row, title="Just In", is_car=False):
        nav_action = self.go_to_cars_page if is_car else self.go_to_bikes_page
        prev_button = ft.Container(
            content=ft.Text("◀", size=16, color=self.theme["dark_gray"]), bgcolor=self.theme["clean_white"], border_radius=30, padding=8,
            shadow=ft.BoxShadow(blur_radius=4, color=self.theme["shadow_light"], offset=ft.Offset(0, 2)), ink=True, on_click=lambda _: self._scroll_carousel(carousel_row, -1)
        )
        next_button = ft.Container(
            content=ft.Text("▶", size=16, color=self.theme["dark_gray"]), bgcolor=self.theme["clean_white"], border_radius=30, padding=8,
            shadow=ft.BoxShadow(blur_radius=4, color=self.theme["shadow_light"], offset=ft.Offset(0, 2)), ink=True, on_click=lambda _: self._scroll_carousel(carousel_row, 1)
        )
        safe_carousel_area = ft.Row([prev_button, ft.Container(content=carousel_row, expand=True, clip_behavior=ft.ClipBehavior.HARD_EDGE), next_button], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        return ft.Container(
            content=ft.Column([ft.Row([ft.Text(title, size=18, weight="bold", color=self.theme["dark_gray"]), ft.Container(expand=True), ft.TextButton("View All", style=ft.ButtonStyle(color=self.theme["primary_blue"]), on_click=nav_action)]), safe_carousel_area], spacing=10),
            padding=16, bgcolor=self.theme["clean_white"], border_radius=12, margin=ft.margin.only(bottom=16)
        )

    def _scroll_carousel(self, carousel_row, direction):
        if len(carousel_row.controls) > 3:
            if direction == -1:
                last = carousel_row.controls.pop()
                carousel_row.controls.insert(0, last)
            else:
                first = carousel_row.controls.pop(0)
                carousel_row.controls.append(first)
            carousel_row.update()

    # ========== 🌟 MODULAR DETAIL VIEW ==========
    def show_detail_view(self, item):
        category = item.get("category", "")
        
        if category in ["Job", "Name Card"]:
            def close_popup(e):
                dialog.open = False
                self.main_page.update()
                
            bg_dark = "#1E222A"; text_main = "#FFFFFF"; text_muted = "#9CA3AF"; accent_color = self.theme["accent_yellow"]
            raw_db = item.get("raw_data", {})
            title_text = item.get("title", "Details")
            desc_text = item.get("description", "No description provided.")
            price_val = float(item.get("price", 0))
            price_text = f"RM {price_val:,.2f}" if price_val > 0 else "Negotiable"
            
            company = raw_db.get("company_name", item.get("company_name", "Company Name Not Provided"))
            biz_type = raw_db.get("business_type", item.get("business_type", "Corporate"))
            contact_person = raw_db.get("contact_person", item.get("seller", "Unknown"))
            loc = raw_db.get("state", item.get("location", "Malaysia"))
            job_type = raw_db.get("job_type", item.get("job_type", "Full Time"))
            vacancies = raw_db.get("vacancies", item.get("vacancies", "1"))
            experience = raw_db.get("experience", item.get("experience", "Not specified"))
            gender = raw_db.get("gender", item.get("gender", "Any"))
            email_id = raw_db.get("email", item.get("email", "Not provided"))
            phone_num = raw_db.get("phone", item.get("phone", ""))
            
            def open_whatsapp(e):
                if phone_num:
                    clean_phone = str(phone_num).replace("+", "").replace(" ", "").replace("-", "")
                    wa_url = f"https://wa.me/{clean_phone}?text=Hi, I saw your listing ({title_text}) on ZIG ZAG."
                    if self.main_page: self.main_page.launch_url(wa_url)
                else:
                    self.show_error_message("⚠️ No valid phone number provided.")

            header_section = ft.Column([
                ft.Text(f"Opportunity – {title_text}", size=18, weight="bold", color=text_main, text_align=ft.TextAlign.CENTER),
                ft.Text(f"🏢 {company} ({biz_type})", size=13, color=text_muted, text_align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2)

            def detail_row(icon, label_en, label_my, value, val_color=text_main, is_bold=False):
                return ft.Row([ft.Text(icon, size=16), ft.Column([ft.Text(f"{label_en} / {label_my}", size=10, color=text_muted, weight="bold"), ft.Text(str(value), size=13, color=val_color, weight="bold" if is_bold else "normal")], spacing=0)], spacing=10)

            grid_section = ft.Row([
                ft.Column([detail_row("📍", "Location", "Lokasi", loc), detail_row("💼", "Job Type", "Jenis Pekerjaan", job_type), detail_row("👥", "Vacancies", "Kekosongan", vacancies)], expand=True, spacing=15),
                ft.Column([detail_row("💰", "Salary", "Gaji", price_text, val_color=accent_color, is_bold=True), detail_row("🎓", "Experience", "Pengalaman", experience), detail_row("🚻", "Gender", "Jantina", gender)], expand=True, spacing=15),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

            desc_section = ft.Column([ft.Text("Description / Penerangan:", size=13, weight="bold", color=accent_color), ft.Container(content=ft.Text(f'"{desc_text}"', size=13, color=text_main, italic=True, selectable=True), padding=15, bgcolor="#2D3748", border_radius=8, border=ft.border.all(1, "#4A5568"))], spacing=5)
            contact_section = ft.Column([ft.Text("Contact Person / Wakil: " + contact_person, size=13, color=text_muted), ft.Text("Email / E-mel: " + email_id, size=13, color=text_muted)], spacing=2)
            wa_btn = ft.Container(content=ft.Row([ft.Text("💬", size=18), ft.Text("Apply via WhatsApp", color=self.theme["brand_black"], weight="bold", size=14)], alignment=ft.MainAxisAlignment.CENTER), bgcolor=accent_color, on_click=open_whatsapp, border_radius=25, height=45, width=250, ink=True, shadow=ft.BoxShadow(blur_radius=6, color="#00000040", offset=ft.Offset(0, 2)))

            content_col = ft.Column([header_section, ft.Divider(color="#4A5568", height=20), grid_section, ft.Divider(color="#4A5568", height=20), desc_section, ft.Divider(color="#4A5568", height=20), contact_section, ft.Container(height=10), wa_btn, ft.Container(height=5), ft.Text(f"Posted / Diterbitkan: {item.get('posted', 'Just now')}", size=10, color="#6B7280", text_align=ft.TextAlign.CENTER)], tight=True, spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER, scroll=ft.ScrollMode.AUTO)
            
            dialog = ft.AlertDialog(
                title=ft.Row([ft.Text(f"{item.get('emoji', '💼')} Details", weight="bold", size=14, color=text_main), ft.Container(expand=True), ft.Container(content=ft.Text("❌ Close", weight="bold", color=self.theme["price_red"], size=13), padding=5, border_radius=5, ink=True, on_click=close_popup)]),
                content=ft.Container(content=content_col, width=450, padding=10), bgcolor=bg_dark, shape=ft.RoundedRectangleBorder(radius=16),
            )
            self.main_page.overlay.append(dialog)
            dialog.open = True
            self.main_page.update()
            return  

        self.current_view = "detail"
        self.current_detail_item = item
        if hasattr(self, 'sticky_top_ad'): self.sticky_top_ad.visible = False; self.sticky_top_ad.update()
        
        def handle_back(btn): self.go_home(None)
        def handle_chat(item_data, btn): self.show_success_message(f"Opening WhatsApp for {item_data.get('seller', 'Seller')}...")
        def handle_call(item_data, btn): self.show_success_message(f"Calling {item_data.get('seller_phone', 'Seller')}...")
        def handle_share(item_data, btn):
            if hasattr(self.main_page, 'snack_bar'):
                self.main_page.set_clipboard("Check out this item on ZIG ZAG!")
                self.show_success_message("Link Copied!")

        try:
            detail_content = get_professional_detail_view(
                item=item, theme=self.theme, on_back=handle_back, 
                on_chat=handle_chat, on_call=handle_call, on_fav=lambda i,b: None, on_share=handle_share
            )
        except Exception as e:
            logging.error(f"Detail view error: {e}")
            self.show_error_message("⚠️ Error loading item details.")
            detail_content = ft.Text("Error loading detail view.", color="red")

        self.scrollable_frame.controls.clear()
        self.scrollable_frame.controls.append(detail_content)
        self.scrollable_frame.update()