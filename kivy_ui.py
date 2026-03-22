import os
import webbrowser
import requests
from io import BytesIO
from PIL import Image as PILImage
import time 
import sqlite3 

# ==========================================
# ---> KIVY IMPORTS (NEW ENGINE) <---
# ==========================================
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.image import AsyncImage, Image as KivyImage
from kivy.graphics import Color, Line, RoundedRectangle
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.modalview import ModalView
from kivy.lang import Builder
from kivy.utils import get_color_from_hex

# Kivy Window Size for testing
Window.size = (1200, 800)

# ---> NEON STYLES (ZIG-ZAG THEME) <---
Builder.load_string("""
<NeonHeader@BoxLayout>:
    canvas.before:
        Color:
            rgba: 1, 0, 1, 1 # Neon Pink
        Line:
            width: 1.5
            rectangle: (self.x, self.y, self.width, self.height)

<NeonSidebar@BoxLayout>:
    canvas.before:
        Color:
            rgba: 0, 1, 1, 1 # Neon Cyan
        Line:
            width: 1.5
            rectangle: (self.x, self.y, self.width, self.height)

<NeonCard@BoxLayout>:
    orientation: 'vertical'
    padding: dp(15)
    spacing: dp(10)
    size_hint: None, None
    size: dp(280), dp(360)
    canvas.before:
        Color:
            rgba: 0.05, 0.05, 0.05, 0.85 # True Glass Transparency
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [15]
        Color:
            rgba: 0, 1, 1, 1 # Neon Cyan Border
        Line:
            width: 1.5
            rounded_rectangle: (self.x, self.y, self.width, self.height, 15)

<NeonAds@BoxLayout>:
    size_hint_y: None
    height: dp(120)
    canvas.before:
        Color:
            rgba: 0.05, 0.05, 0.05, 0.85
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [10]
        Color:
            rgba: 0, 1, 1, 1
        Line:
            width: 1.5
            rounded_rectangle: (self.x, self.y, self.width, self.height, 10)
""")

class CarDashboardUI(FloatLayout):
    def __init__(self, parent_app=None, action_callback=None, **kwargs):
        super().__init__(**kwargs)
        self.parent_app = parent_app
        # action_callback dummy if testing directly
        self.action_callback = action_callback if action_callback else self.dummy_search
        
        try:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))
        except NameError:
            self.base_dir = os.getcwd()
            
        self.price_labels = [] 
        self.bidding_labels = [] 
        self.pulse_state = True
        self.blink_state = True 
        self.fav_count = 0 
        self.sidebar_visible = True # Fixed Sidebar
        self.is_loc_expanded = False
        
        # ---> ORIGINAL DATA LISTS INTACT <---
        self.locations_list = ["Entire Malaysia", "Johor", "Kedah", "Kelantan", "Kuala Lumpur", "Labuan", "Melaka", "Negeri Sembilan", "Pahang", "Penang", "Perak", "Perlis", "Putrajaya", "Selangor"]
        
        self.brand_models = {
            "Perodua": ["All Perodua", "Myvi", "Axia", "Bezza", "Alza", "Aruz", "Ativa"],
            "Proton": ["All Proton", "Saga", "Persona", "Iriz", "X50", "X70", "X90", "Exora"],
            "Toyota": ["All Toyota", "Vios", "Yaris", "Corolla", "Camry", "Hilux", "Alphard", "Vellfire"],
            "Honda": ["All Honda", "City", "Civic", "HR-V", "CR-V", "Jazz", "Accord"],
            "Nissan": ["All Nissan", "Almera", "Serena", "X-Trail", "Navara"],
            "Mazda": ["All Mazda", "Mazda 2", "Mazda 3", "CX-3", "CX-5", "CX-8"],
            "BMW": ["All BMW", "3 Series", "5 Series", "X3", "X5", "7 Series"]
        }
        
        self.expanded_category = None
        
        self.all_categories = {
            "Vehicles": ["Cars", "Motorcycles","Accessories & Parts", "Lorry & Bus"], 
            "Properties": [ "Properties for Sale", "Properties for Rent",],
            "Electronics": ["Mobile Phones & Gadgets", "TV/Audio/Video", "Computers & Accessories", "Cameras & Photography", "Games & Consoles", ],
            "Home & Personal Items": ["Home Appliances & Kitchen","Furniture & Decoration","Bed & Bath", "Garden Items", "Moms & Kids", ],
            "Leisure/Sports/Hobbies": ["Textbooks", "Sports & Outdoors", "Hobby & Collectibles", "Music/Movies/Books/Magazines","Music Instruments",],
            "Jobs & Services": ["Jobs", "Services", ],
        }

        self.setup_ui()
        Clock.schedule_interval(self.animate_pulse, 0.6)
        Clock.schedule_interval(self.scroll_ticker, 0.05)

    def dummy_search(self, term):
        print(f"Searching for: {term}")

    def setup_ui(self):
        # 1. TRUE BACKGROUND IMAGE (bg2.jpg)
        try:
            bg_path = os.path.join(self.base_dir, "bg2.jpg")
            bg = KivyImage(source=bg_path, allow_stretch=True, keep_ratio=False)
            self.add_widget(bg)
        except Exception as e:
            print("BG Load Error:", e)

        # Main Layout Wrapper
        main_layout = BoxLayout(orientation='vertical')
        self.add_widget(main_layout)

        # 2. HEADER
        from kivy.factory import Factory
        header = Factory.NeonHeader(size_hint_y=None, height=75, orientation='horizontal', padding=10, spacing=10)
        
        logo_btn = Button(text="[b]🚘 ZIG-ZAG[/b]", markup=True, color=get_color_from_hex("#39FF14"), background_color=(0,0,0,0), size_hint_x=None, width=150)
        search_input = TextInput(hint_text="🔍 Search brand, model...", multiline=False, size_hint_y=None, height=40, pos_hint={'center_y': 0.5}, background_color=get_color_from_hex("#1A1A1A"), foreground_color=get_color_from_hex("#00FFFF"))
        search_btn = Button(text="Search Now", color=get_color_from_hex("#00FFFF"), background_color=(0,0,0,0), size_hint_x=None, width=100, size_hint_y=None, height=40, pos_hint={'center_y': 0.5})
        
        self.fav_btn = Button(text="🤍 0", color=get_color_from_hex("#FF00FF"), background_color=(0,0,0,0), size_hint_x=None, width=80)
        account_lbl = Label(text="[size=12]Login to[/size]\n[b]👤 My Account[/b]", markup=True, color=get_color_from_hex("#39FF14"), size_hint_x=None, width=100)
        admin_btn = Button(text="⚙️ Admin", color=get_color_from_hex("#FF00FF"), background_color=(0,0,0,0), size_hint_x=None, width=80)

        header.add_widget(logo_btn)
        header.add_widget(search_input)
        header.add_widget(search_btn)
        header.add_widget(self.fav_btn)
        header.add_widget(account_lbl)
        header.add_widget(admin_btn)

        # 3. TICKER
        ticker_bg = BoxLayout(size_hint_y=None, height=35)
        with ticker_bg.canvas.before:
            Color(0.04, 0.04, 0.04, 1)
            self.rect = RoundedRectangle(pos=ticker_bg.pos, size=ticker_bg.size)
        ticker_bg.bind(pos=self._update_rect, size=self._update_rect)
        
        self.ticker_lbl = Label(text="[b]🔴 LIVE UPDATES: 🇲🇾 Local: ⛽ RON95 RM 2.05 | ⛽ Diesel RM 2.95  •••  ⚡ EV Charge: RM 1.20/kWh[/b]", markup=True, color=get_color_from_hex("#39FF14"))
        ticker_bg.add_widget(self.ticker_lbl)

        # 4. BODY (Sidebar + Scroll Area)
        body = BoxLayout(orientation='horizontal')
        
        # SIDEBAR (Fixed)
        sidebar = Factory.NeonSidebar(orientation='vertical', size_hint_x=None, width=300, padding=10, spacing=5)
        sidebar.add_widget(Label(text="[b]💰 Sort Options[/b]", markup=True, color=get_color_from_hex("#FF00FF"), size_hint_y=None, height=30, halign="left"))
        sidebar.add_widget(Button(text="Sort by: Newest", background_color=(0,0,0,0), color=get_color_from_hex("#00FFFF"), size_hint_y=None, height=30))
        sidebar.add_widget(Label(text="[b]📍 Location[/b]", markup=True, color=get_color_from_hex("#FF00FF"), size_hint_y=None, height=30, halign="left"))
        sidebar.add_widget(Button(text="Entire Malaysia ▼", background_color=(0,0,0,0), color=get_color_from_hex("#00FFFF"), size_hint_y=None, height=30))
        
        sidebar.add_widget(Label(text="[b]📂 ALL CATEGORIES[/b]", markup=True, color=get_color_from_hex("#39FF14"), size_hint_y=None, height=40))
        
        # Accordion substitute for Kivy
        cat_scroll = ScrollView()
        cat_box = BoxLayout(orientation='vertical', size_hint_y=None)
        cat_box.bind(minimum_height=cat_box.setter('height'))
        for cat in self.all_categories.keys():
            btn = Button(text=f"▶ {cat}", background_color=(0,0,0,0), color=get_color_from_hex("#FFFFFF"), size_hint_y=None, height=40, text_size=(250, None), halign="left")
            cat_box.add_widget(btn)
        cat_scroll.add_widget(cat_box)
        sidebar.add_widget(cat_scroll)

        # MAIN CONTENT SCROLL (Fixed Grid Layout built-in Kivy)
        self.scrollable_frame = ScrollView(do_scroll_x=False)
        self.content_grid = BoxLayout(orientation='vertical', size_hint_y=None, padding=20, spacing=20)
        self.content_grid.bind(minimum_height=self.content_grid.setter('height'))
        self.scrollable_frame.add_widget(self.content_grid)

        body.add_widget(sidebar)
        body.add_widget(self.scrollable_frame)

        main_layout.add_widget(header)
        main_layout.add_widget(ticker_bg)
        main_layout.add_widget(body)

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def scroll_ticker(self, dt):
        pass # Ticker animation logic can be expanded here

    def animate_pulse(self, dt):
        pass

    # ---> ORIGINAL DISPLAY LOGIC INTACT <---
    def display_ads(self):
        from kivy.factory import Factory
        ad_frame = Factory.NeonAds()
        try:
            ad_path = os.path.join(self.base_dir, "my_ad.png")
            ad_img = KivyImage(source=ad_path, allow_stretch=True, keep_ratio=False)
            ad_frame.add_widget(ad_img)
        except:
            ad_frame.add_widget(Label(text="[i]📢 PROMOTION: Book Your Ad Slot Now![/i]", markup=True, color=get_color_from_hex("#00FFFF")))
        self.content_grid.add_widget(ad_frame)

    def display_data(self, data_list, category_type="Cars"):
        self.content_grid.clear_widgets()
        self.price_labels.clear() 
        self.display_ads()

        if not data_list:
            self.content_grid.add_widget(Label(text="[b]No items found.[/b]", markup=True, size_hint_y=None, height=100))
            return

        cars_list = [item for item in data_list if item.get('category') != "Motorcycles" and ('engine' in item or item.get('category') == "Cars")]
        bikes_list = [item for item in data_list if item.get('category') == "Motorcycles"]

        if cars_list:
            self.content_grid.add_widget(Label(text="[b]🚗 CARS[/b]", markup=True, color=get_color_from_hex("#FF00FF"), size_hint_y=None, height=40, text_size=(1000, None), halign='left'))
            self._render_car_cards(cars_list)
            
        if bikes_list:
            self.content_grid.add_widget(Label(text="[b]🏍️ MOTORCYCLES[/b]", markup=True, color=get_color_from_hex("#00FFFF"), size_hint_y=None, height=40, text_size=(1000, None), halign='left'))
            self._render_second_hand_cards(bikes_list)

    # ---> KIVY GRID LAYOUT (Natively prevents moving/stretching) <---
    def _render_car_cards(self, data_list):
        from kivy.factory import Factory
        # cols=3 exactly enforces the 3-box grid without movement
        grid = GridLayout(cols=3, spacing=20, size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))

        for car in data_list:
            card = Factory.NeonCard()
            
            img_path = car.get('image', '')
            photo = AsyncImage(source=img_path, allow_stretch=True, keep_ratio=False, size_hint_y=None, height=170)
            card.add_widget(photo)
            
            title = f"{car.get('brand', '')} {car.get('model', '')}"[:25]
            card.add_widget(Label(text=f"[b]{title}[/b]", markup=True, size_hint_y=None, height=30, text_size=(250, None), halign='left'))
            
            emi = float(car.get('loan', 0))
            card.add_widget(Label(text=f"[b]RM {emi:,.0f} / month[/b]", markup=True, color=get_color_from_hex("#39FF14"), size_hint_y=None, height=30, text_size=(250, None), halign='left'))
            
            cash = float(car.get('price', 0))
            card.add_widget(Label(text=f"Cash: RM {cash:,.2f}", color=get_color_from_hex("#AAAAAA"), size_hint_y=None, height=20, text_size=(250, None), halign='left'))
            
            year = car.get('year', 'N/A')
            card.add_widget(Label(text=f"Year: {year}", color=get_color_from_hex("#00FFFF"), size_hint_y=None, height=20, text_size=(250, None), halign='left'))
            
            btn = Button(text="[b]📖 View Details[/b]", markup=True, background_color=(0,0,0,0), color=get_color_from_hex("#FF00FF"), size_hint_y=None, height=40)
            btn.bind(on_press=lambda instance, c=car: self.show_full_details(c))
            card.add_widget(btn)

            grid.add_widget(card)
        
        self.content_grid.add_widget(grid)

    def _render_second_hand_cards(self, data_list):
        from kivy.factory import Factory
        grid = GridLayout(cols=3, spacing=20, size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))

        for item in data_list:
            card = Factory.NeonCard()
            card.height = 320 # Slightly shorter for second hand
            
            img_path = item.get('img_1') or item.get('image', '')
            photo = AsyncImage(source=img_path, allow_stretch=True, keep_ratio=False, size_hint_y=None, height=180)
            card.add_widget(photo)
            
            raw_title = item.get('title') or f"{item.get('brand', '')} {item.get('model', '')}"
            title = raw_title[:22] + "..." if len(raw_title) > 25 else raw_title
            card.add_widget(Label(text=f"[b]{title}[/b]", markup=True, size_hint_y=None, height=30, text_size=(250, None), halign='left'))
            
            price = float(item.get('price', 0))
            card.add_widget(Label(text=f"[b]RM {price:,.2f}[/b]", markup=True, color=get_color_from_hex("#39FF14"), size_hint_y=None, height=30, text_size=(250, None), halign='left'))
            
            loc = item.get('location', 'Malaysia')
            card.add_widget(Label(text=f"📍 {loc}", color=get_color_from_hex("#00FFFF"), size_hint_y=None, height=20, text_size=(250, None), halign='left'))

            btn = Button(text="[b]📖 View Details[/b]", markup=True, background_color=(0,0,0,0), color=get_color_from_hex("#FF00FF"), size_hint_y=None, height=40)
            btn.bind(on_press=lambda instance, i=item: self.show_full_details(i))
            card.add_widget(btn)

            grid.add_widget(card)
            
        self.content_grid.add_widget(grid)

    def show_full_details(self, car):
        # Kivy ModalView replaces CTkToplevel perfectly
        popup = ModalView(size_hint=(0.9, 0.9), background_color=(0,0,0,0.9))
        box = BoxLayout(orientation='vertical', padding=20, spacing=20)
        box.add_widget(Label(text="[b]🚘 PREMIUM DETAILS[/b]", markup=True, font_size=24, color=get_color_from_hex("#39FF14"), size_hint_y=None, height=40))
        
        brand = car.get('brand', 'Unknown')
        model = car.get('model', 'Item')
        box.add_widget(Label(text=f"{brand} {model} Details loaded successfully. (Full UI will be connected here)", font_size=18))
        
        close_btn = Button(text="Close", size_hint_y=None, height=50, background_color=(1,0,0,1))
        close_btn.bind(on_press=popup.dismiss)
        box.add_widget(close_btn)
        
        popup.add_widget(box)
        popup.open()

# ==========================================
# ---> TEST RUNNER (RUN THIS FILE DIRECTLY) <---
# ==========================================
if __name__ == "__main__":
    class TestApp(App):
        def build(self):
            ui = CarDashboardUI()
            
            # Creating some dummy data to show you the 3-box grid
            dummy_data = [
                {'category': 'Cars', 'brand': 'Proton', 'model': 'Saga', 'loan': 350, 'price': 35000, 'year': 2022},
                {'category': 'Cars', 'brand': 'Perodua', 'model': 'Myvi', 'loan': 450, 'price': 45000, 'year': 2023},
                {'category': 'Cars', 'brand': 'Honda', 'model': 'City', 'loan': 850, 'price': 85000, 'year': 2021},
                {'category': 'Motorcycles', 'brand': 'Yamaha', 'model': 'Y15ZR', 'price': 8000, 'location': 'Penang'},
                {'category': 'Motorcycles', 'brand': 'Honda', 'model': 'RS150R', 'price': 7500, 'location': 'KL'}
            ]
            
            # Calling your exact logic to render
            Clock.schedule_once(lambda dt: ui.display_data(dummy_data), 1)
            
            return ui

    TestApp().run()