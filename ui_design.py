import flet as ft
import webbrowser

class CarDashboardUI(ft.Container):
    def __init__(self, *args, **kwargs):
        super().__init__()
        self.expand = True  
        
        if len(args) >= 2:
            self.main_page = args[0]
            self.main_app = args[1]
        else:
            self.main_page = kwargs.get('page')
            self.main_app = kwargs.get('parent')
            
        self.action_callback = kwargs.get('action_callback')
        if not self.action_callback and len(args) >= 3:
            self.action_callback = args[2]
            
        self.neon_cyan = "#00FFFF"
        self.neon_green = "#39FF14"
        self.neon_pink = "#FF00FF"
        self.neon_yellow = "#FFFF00"
        
        self.glass_bg = "#22000000" 
        
        self.selected_item = None 
        self.expanded_category = None

        self.all_categories = {
            "Vehicles": ["Cars", "Motorcycles", "Accessories & Parts", "Lorry & Bus"], 
            "Properties": ["Properties for Sale", "Properties for Rent"],
            "Electronics": ["Mobile Phones & Gadgets", "TV/Audio/Video", "Computers & Accessories"],
            "Home & Personal Items": ["Home Appliances", "Furniture", "Bed & Bath"],
            "Leisure/Sports/Hobbies": ["Gaming", "Sports", "Books"],
            "Business To Business": ["Supplies", "Machinery"],
            "Pets": ["Dogs", "Cats", "Food"],
            "Jobs & Services": ["Full-time", "Part-time", "Services"],
        }

        self.rgb_gradient = ft.LinearGradient(
            begin=ft.Alignment(-1.0, -1.0),
            end=ft.Alignment(1.0, 1.0),
            colors=[
                self.neon_cyan, self.neon_pink, self.neon_yellow, 
                self.neon_green, "#8A2BE2", "#FFA500" 
            ]
        )

        self.content = self.create_ui()

    def create_ui(self):
        header = self._build_header()
        
        self.navbar = self._build_horizontal_navbar()

        self.scrollable_frame = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self.main_container = ft.Container(expand=True, padding=10, content=self.scrollable_frame, bgcolor="transparent")

        return ft.Container(
            expand=True,
            content=ft.Column([header, self.navbar, self.main_container], expand=True, spacing=10), 
            image=ft.DecorationImage(src="testing.jpg", fit="cover"),
            padding=10
        )

    # =======================================================
    # UPDATE: menu_position=ft.PopupMenuPosition.UNDER சேர்க்கப்பட்டுள்ளது
    # =======================================================
    def _build_horizontal_navbar(self):
        menu_items = []
        
        for cat, subcats in self.all_categories.items():
            pop_items = []
            for sub in subcats:
                pop_items.append(
                    ft.PopupMenuItem(
                        content=ft.Text(sub),
                        on_click=lambda e, s=sub: self.select_sub_category(s)
                    )
                )
                
            menu_items.append(
                ft.PopupMenuButton(
                    content=ft.Container(
                        content=ft.Text(cat, color="white", weight="bold", size=13),
                        padding=ft.padding.only(left=12, right=12, top=8, bottom=8),
                        border_radius=10,
                        ink=True,
                    ),
                    items=pop_items,
                    bgcolor="#1A1A1A",
                    menu_position=ft.PopupMenuPosition.UNDER # <--- ERROR FIX
                )
            )

        location_btn = ft.PopupMenuButton(
            content=ft.Container(
                content=ft.Row([ft.Text("📍 Location", color="white", size=12, weight="bold"), ft.Text("▼", color="grey", size=10)]),
                padding=ft.padding.only(left=15, right=15, top=5, bottom=5),
                border=ft.border.all(1, self.neon_cyan),
                border_radius=8,
                ink=True
            ),
            items=[
                ft.PopupMenuItem(content=ft.Text("Entire Malaysia")), 
                ft.PopupMenuItem(content=ft.Text("Penang")),          
                ft.PopupMenuItem(content=ft.Text("Kuala Lumpur")),    
            ],
            bgcolor="#1A1A1A",
            menu_position=ft.PopupMenuPosition.UNDER # <--- ERROR FIX
        )

        sort_btn = ft.PopupMenuButton(
            content=ft.Container(
                content=ft.Row([ft.Text("💰 Sort By Price", color="white", size=12, weight="bold"), ft.Text("▼", color="grey", size=10)]),
                padding=ft.padding.only(left=15, right=15, top=5, bottom=5),
                border=ft.border.all(1, self.neon_yellow),
                border_radius=8,
                ink=True
            ),
            items=[
                ft.PopupMenuItem(content=ft.Text("Default")),      
                ft.PopupMenuItem(content=ft.Text("Low to High")),  
                ft.PopupMenuItem(content=ft.Text("High to Low")),  
            ],
            bgcolor="#1A1A1A",
            menu_position=ft.PopupMenuPosition.UNDER # <--- ERROR FIX
        )

        location_sort = ft.Row([location_btn, sort_btn], spacing=15)

        inner_nav = ft.Container(
            bgcolor="#111111",
            padding=ft.padding.only(left=20, right=20),
            border_radius=18,
            height=55,
            content=ft.Row([
                ft.Row(menu_items, spacing=5),
                ft.Container(expand=True),
                location_sort
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
        )

        return ft.Container(
            content=inner_nav,
            gradient=self.rgb_gradient,
            padding=3,
            border_radius=21,
            shadow=ft.BoxShadow(blur_radius=15, color="rgba(0, 255, 255, 0.2)")
        )

    def select_sub_category(self, sub):
        self.selected_item = sub
        if self.action_callback:
            self.action_callback(sub)

    def go_home(self):
        self.selected_item = None
        self.expanded_category = None
        self.safe_action_callback("") 

    # =======================================================
    # HEADER LOGIC (UNALTERED)
    # =======================================================
    def _build_header(self):
        left_space = ft.Container(width=100) 

        self.search_entry = ft.TextField(
            hint_text="🔍 Search for cars, properties...", 
            height=40, expand=True, bgcolor="transparent", 
            color="white", border_color="transparent", 
            text_size=13, content_padding=10
        )
        
        search_box = ft.Container(
            content=ft.Row([
                self.search_entry,
                ft.ElevatedButton("Search", bgcolor="transparent", color="white", style=ft.ButtonStyle(side=ft.BorderSide(1, self.neon_pink), shape=ft.RoundedRectangleBorder(radius=8)), on_click=lambda _: self.safe_action_callback(self.search_entry.value))
            ]),
            width=380, 
            padding=ft.padding.only(left=10, right=5, top=2, bottom=2),
            border=ft.border.all(2, "#8A2BE2"),
            border_radius=15,
            bgcolor="#1A1A1A", 
            shadow=ft.BoxShadow(blur_radius=15, color="rgba(138, 43, 226, 0.3)"),
        )

        center_col = ft.Column([
            ft.Row([
                ft.Text("ZIG-ZAG", size=24, weight="bold", color=self.neon_yellow),
                ft.Text("🚦", size=24), 
                ft.Text("ONLINE SECOND HAND MARKET PLACE", size=24, weight="bold", color=self.neon_cyan) 
            ], alignment=ft.MainAxisAlignment.CENTER, spacing=10),
            
            ft.Text("Buy Smart. Sell Fast.", size=14, color="white", weight="bold", text_align=ft.TextAlign.CENTER),
            
            ft.Container(height=5),
            search_box
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4, expand=True)

        sell_btn = ft.Container(
            content=ft.Text(" SELL ", color=self.neon_yellow, weight="bold", size=14),
            border=ft.border.all(2, self.neon_yellow), border_radius=8, padding=ft.padding.only(left=15, right=15, top=8, bottom=8), ink=True
        )

        find_btn = ft.Container(
            content=ft.Text(" FIND ", color=self.neon_cyan, weight="bold", size=14),
            border=ft.border.all(2, self.neon_cyan), border_radius=8, padding=ft.padding.only(left=15, right=15, top=8, bottom=8), ink=True
        )

        right_actions = ft.Column([
            ft.Row([
                ft.Text("🤍", size=20, color="white"),
                ft.Container(width=10),
                ft.Text("👤 My Account ▼", size=13, color="white", weight="bold"),
                ft.Container(width=10),
                ft.ElevatedButton("⚙️ Admin", bgcolor="transparent", color="white", style=ft.ButtonStyle(side=ft.BorderSide(1, "white"), shape=ft.RoundedRectangleBorder(radius=8)), on_click=lambda _: self.open_admin_safe())
            ], alignment=ft.MainAxisAlignment.END),
            ft.Container(height=10),
            ft.Row([sell_btn, ft.Container(width=10), find_btn], alignment=ft.MainAxisAlignment.END)
        ], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=5)

        inner_header = ft.Container(
            content=ft.Row([
                left_space,
                center_col,
                right_actions
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.START),
            padding=ft.padding.all(20),
            bgcolor="#111111", 
            border_radius=18,
        )

        return ft.Container(
            content=inner_header,
            gradient=self.rgb_gradient, 
            padding=3, 
            border_radius=21,
            shadow=ft.BoxShadow(blur_radius=20, color="rgba(0, 255, 255, 0.2)")
        )

    def safe_action_callback(self, val):
        if self.action_callback: self.action_callback(val)

    def open_admin_safe(self):
        if hasattr(self.main_app, 'open_admin'): self.main_app.open_admin()

    def toggle_favorite(self, e):
        text_control = e.control.content
        if text_control.value == "🤍":
            text_control.value = "❤️"
        else:
            text_control.value = "🤍"
        text_control.update()

    def _create_ad_banner(self, text="ADVERTISEMENT"):
        return ft.Container(
            content=ft.Row([ft.Text(text, size=16, weight="bold", color="gray")], alignment=ft.MainAxisAlignment.CENTER),
            height=90,
            bgcolor="#1A1A1A",
            border=ft.border.all(1, self.neon_cyan),
            border_radius=10,
            margin=ft.margin.only(bottom=15, top=5)
        )

    def display_data(self, data_list, category_type=""):
        self.scrollable_frame.controls.clear()
        
        self.scrollable_frame.controls.append(self._create_ad_banner("Top Ad Banner (970 x 90)"))
        
        if not data_list:
            self.scrollable_frame.controls.append(ft.Text("No items found.", size=20, color="white"))
            self.scrollable_frame.update()
            return

        if category_type and category_type != "Cars":
            sections = [(f"🌟 {category_type.upper()}", data_list, False)]
        else:
            cars, bikes, electronics, others = [], [], [], []
            for item in data_list:
                cat = item.get('category', '')
                if cat == "Motorcycles": bikes.append(item)
                elif 'engine' in item or cat in ["Cars", "Vehicles"]: cars.append(item)
                elif "Electronics" in cat: electronics.append(item)
                else: others.append(item)
            sections = [("🚗 CARS", cars, True), ("🏍️ MOTORCYCLES", bikes, True), ("📱 ELECTRONICS", electronics, False), ("🛍️ OTHERS", others, False)]

        for title, items, is_vehicle in sections:
            if items:
                header_box = ft.Container(
                    content=ft.Text(title, size=16, weight="bold", color=self.neon_yellow),
                    padding=ft.padding.only(left=20, right=20, top=5, bottom=5),
                    border=ft.border.all(2, self.neon_yellow),
                    border_radius=20, 
                    shadow=ft.BoxShadow(blur_radius=15, color="rgba(255, 255, 0, 0.4)"), 
                    margin=ft.margin.only(bottom=10)
                )
                self.scrollable_frame.controls.append(header_box)
                
                grid = ft.Row(wrap=True, spacing=15, run_spacing=15)
                for item in items: 
                    grid.controls.append(self._create_card(item, is_vehicle))
                self.scrollable_frame.controls.append(grid)
                self.scrollable_frame.controls.append(ft.Container(height=20))
                
                self.scrollable_frame.controls.append(self._create_ad_banner("Ad Banner - Sponsored Content (970 x 90)"))
        
        self.scrollable_frame.update()

    def _create_card(self, item, is_vehicle=False):
        image_url = item.get('image') or item.get('img_1') or "https://picsum.photos/400/250"
        loc = item.get('location', 'Malaysia')
        posted_days = item.get('posted_days', '2 days ago')
        
        raw_price = item.get('price', 0)
        try: price = float(raw_price) if raw_price else 0.0
        except: price = 0.0

        if is_vehicle:
            safe_year = f" {item.get('year')}" if 'year' in item else ""
            title = item.get('brand', '') + ' ' + item.get('model', '') + safe_year if 'brand' in item else item.get('title', 'Item')
            mileage = item.get('mileage', 'N/A')
            
            card_width = 500  
            card_height = 190 
            img_width = 300   
            curve_radius = 15 

            heart_btn = ft.Container(
                content=ft.Text("🤍", size=22),
                on_click=self.toggle_favorite,
                padding=ft.padding.all(5),
                ink=True,
                border_radius=15
            )

            posted_badge = ft.Container(
                content=ft.Text(f"🕒 {posted_days}", size=11, color="white", weight="bold"),
                bgcolor="#AA000000", padding=ft.padding.only(left=8, right=8, top=4, bottom=4), border_radius=10
            )

            img_stack = ft.Stack([
                ft.Image(src=image_url, width=img_width, height=card_height, fit="cover", border_radius=ft.border_radius.only(top_left=curve_radius, bottom_left=curve_radius)),
                ft.Container(content=posted_badge, top=10, left=10), 
                ft.Container(content=heart_btn, top=5, right=5)      
            ], width=img_width, height=card_height)

            find_button = ft.ElevatedButton(
                "VIEW DETAILS", 
                bgcolor="transparent", color="white", 
                style=ft.ButtonStyle(side=ft.BorderSide(1, self.neon_pink), shape=ft.RoundedRectangleBorder(radius=5)), 
                height=30,
                on_click=lambda e, i=item: self.show_details_popup(i) 
            )

            inner_content = ft.Row([
                img_stack, 
                ft.Container(
                    padding=ft.padding.only(left=10, right=10, top=10, bottom=10),
                    expand=True, 
                    content=ft.Column([
                        ft.Text(title[:25] + "..." if len(title) > 25 else title, size=18, weight="bold", color="white", max_lines=1),
                        ft.Text(f"RM {price:,.0f}", size=22, weight="bold", color=self.neon_green),
                        ft.Text(f"Location: {loc[:15]}", size=13, color="gray"),
                        ft.Row([
                            ft.Text("⭐⭐⭐", size=12, color="#FF8C00"), 
                            ft.Text(f", {mileage} km", size=13, color="white")
                        ], spacing=2),
                        ft.Row([
                            ft.Text("✅", size=13, color=self.neon_green),
                            ft.Text("Verified Seller", size=13, color="white")
                        ], spacing=5),
                        ft.Container(content=find_button, alignment=ft.Alignment(1.0, 1.0), expand=True)
                    ], spacing=2)
                )
            ], spacing=0)

        else:
            title = item.get('title') or (item.get('brand', '') + ' ' + item.get('model', ''))
            condition = item.get('condition', 'Used')
            
            card_width = 230  
            card_height = 300 
            img_height = 160  
            curve_radius = 15

            heart_btn_v = ft.Container(
                content=ft.Text("🤍", size=22),
                on_click=self.toggle_favorite,
                padding=ft.padding.all(5),
                ink=True,
                border_radius=15
            )

            posted_badge_v = ft.Container(
                content=ft.Text(f"🕒 {posted_days}", size=10, color="white", weight="bold"),
                bgcolor="#AA000000", padding=ft.padding.only(left=8, right=8, top=4, bottom=4), border_radius=10
            )

            img_stack_v = ft.Stack([
                ft.Image(src=image_url, height=img_height, width=card_width, fit="cover", border_radius=ft.border_radius.only(top_left=curve_radius, top_right=curve_radius)),
                ft.Container(content=posted_badge_v, top=10, left=10), 
                ft.Container(content=heart_btn_v, top=0, right=0)      
            ], width=card_width, height=img_height)

            find_button = ft.ElevatedButton(
                "VIEW DETAILS", 
                bgcolor="transparent", color=self.neon_cyan, 
                style=ft.ButtonStyle(side=ft.BorderSide(1, self.neon_cyan), shape=ft.RoundedRectangleBorder(radius=10)), 
                width=card_width - 20, height=35, 
                on_click=lambda e, i=item: self.show_details_popup(i) 
            )

            inner_content = ft.Column([
                img_stack_v, 
                ft.Container(
                    padding=10, 
                    height=card_height - img_height,
                    content=ft.Column([
                        ft.Text(title[:22] + "..." if len(title) > 22 else title, size=15, weight="bold", color="white"),
                        ft.Text(f"RM {price:,.2f}", size=18, weight="bold", color=self.neon_green),
                        ft.Text(f"📍 {loc[:10]} | 🏷️ {condition}", size=11, color="gray"),
                        ft.Container(expand=True), 
                        find_button 
                    ], spacing=2) 
                )
            ], spacing=0)

        return ft.Container(
            width=card_width + 4, 
            height=card_height + 4,
            gradient=self.rgb_gradient, 
            padding=2, 
            border_radius=curve_radius + 2,
            shadow=ft.BoxShadow(blur_radius=15, color="rgba(0, 255, 255, 0.3)"), 
            content=ft.Container(
                bgcolor="#111111", 
                border_radius=curve_radius,
                content=inner_content
            )
        )

    def show_details_popup(self, item):
        title = item.get('title') or f"{item.get('brand', '')} {item.get('model', '')}"
        
        raw_price = item.get('price', 0)
        try: price = float(raw_price) if raw_price else 0.0
        except: price = 0.0
            
        img = item.get('image') or item.get('img_1') or "https://picsum.photos/600/400"
        loc = item.get('location', 'Malaysia')
        desc = item.get('description') or item.get('seller_notes') or "No additional description provided by the seller."
        wa_link = f"https://wa.me/{item.get('phone', '')}?text=Hi, I saw your {title} in ZIG-ZAG"
        
        def close_dialog(e):
            dlg.open = False
            self.main_page.update()

        is_car = 'engine' in item or 'mileage' in item or 'transmission' in item or item.get('category') in ["Cars", "Vehicles", "Motorcycles"]
        
        details_column = ft.Column(spacing=5)
        
        if is_car:
            brand_name = f"{item.get('brand', '')} {item.get('model', '')}"
            raw_loan = item.get('loan', 0)
            try: loan = float(raw_loan) if raw_loan else 0.0
            except: loan = 0.0
            
            details = [
                ("👤 Seller", item.get('seller_name', 'Premium Dealer')),
                ("🚘 Brand & Name", brand_name),
                ("⚙️ Engine CC", item.get('engine', 'N/A')),
                ("🛣️ Mileage", f"{item.get('mileage', 'N/A')} km"),
                ("🎨 Color", item.get('color', 'N/A')),
                ("🕹️ Gearbox", item.get('transmission', 'Auto')),
                ("🏷️ Road Tax", f"RM {item.get('roadtax', '0')}"),
                ("🛡️ Insurance", f"RM {item.get('insurance', '0')}"),
                ("💵 Down Payment", f"RM {item.get('dp', '0.00')}"),
                ("🏦 Loan (Monthly)", f"RM {loan:,.2f}"),
            ]
        else:
            details = [
                ("🏷️ Condition", item.get('condition', 'Used')),
                ("🚚 Delivery", item.get('delivery', 'N/A')),
                ("🛡️ Warranty", item.get('warranty', 'N/A')),
                ("🤝 Negotiable", "Yes" if item.get('is_nego') else "No"),
            ]
            
        for icon_key, val in details:
            details_column.controls.append(
                ft.Row([
                    ft.Text(f"{icon_key}:", weight="bold", color="gray", width=150),
                    ft.Text(str(val), color="white", weight="bold", expand=True)
                ])
            )

        dlg = ft.AlertDialog(
            title=ft.Text(f"🌟 {title}", color=self.neon_yellow, weight="bold"),
            content=ft.Container(
                width=450, 
                content=ft.Column([
                    ft.Image(src=img, height=220, fit="cover", border_radius=10), 
                    ft.Container(height=10),
                    ft.Row([
                        ft.Text(f"💰 RM {price:,.2f}", size=22, weight="bold", color=self.neon_green), 
                        ft.Text(f"📍 {loc}", size=14, color="white", weight="bold")
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Container(height=10),
                    ft.Container(content=details_column, padding=15, bgcolor="#1A1A1A", border_radius=10),
                    ft.Container(height=10),
                    ft.Text("📝 Description:", size=16, weight="bold", color=self.neon_pink),
                    ft.Text(desc, size=14, color="white", max_lines=6),
                ], tight=True, scroll=ft.ScrollMode.AUTO)
            ),
            bgcolor="#111111",
            actions=[
                ft.ElevatedButton("💬 Chat on WhatsApp", bgcolor="#25D366", color="white", on_click=lambda _: webbrowser.open(wa_link)),
                ft.TextButton("Close ❌", on_click=close_dialog)
            ]
        )

        if self.main_page:
            self.main_page.overlay.append(dlg)
            dlg.open = True
            self.main_page.update()