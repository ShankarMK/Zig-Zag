import flet as ft
import time
import asyncio
import logging
import db_manager

# 🌟 Master's External Forms Import
try:
    from car_form import CarForm
    from motorcycle_form import MotorcycleForm
    from general_item_form import GeneralItemsForm
    from job_form import JobRequestForm  
    from namecard_form import NameCardForm
except ImportError as e:
    logging.error(f"External Form Import Warning: {e}. Please ensure your form files have these classes.")

class SellManagerMixin:
    # ==========================================
    # 🌟 MULTI-STEP SELL FLOW 
    # ==========================================
    def open_sell_category_picker(self, e):
        self.sell_category = None
        self.sell_user_type = None
        self.temp_selected_cat = None
        self.show_step_1_category(is_initial_open=True)

    def show_step_1_category(self, is_initial_open=False):
        self.sell_dialog.bgcolor = "#1E222A" 
        bg_dark = "#1E222A"; card_bg = "#2D3748"; text_main = "#FFFFFF"; text_muted = "#9CA3AF"; accent = self.theme["accent_yellow"]

        def on_cat_click(e_click, cat_id): 
            self.temp_selected_cat = cat_id
            self.show_step_1_category(is_initial_open=False) 
            
        def handle_continue(e):
            if self.temp_selected_cat:
                self.sell_category = self.temp_selected_cat
                # 🌟 SMART SKIP: Profile இருந்தா நேரா Step 4-க்கு போகும்
                if self.is_registered_seller or (self.saved_seller_profile and self.saved_seller_profile.get("name")):
                    self.is_registered_seller = True
                    self.check_and_show_step_4()
                else:
                    self.show_step_routing_loading() 

        header_row = ft.Row([
            ft.Text("Step 1/3 | Langkah 1", color=accent, weight="bold", size=14),
            ft.Container(expand=True), 
            ft.Container(content=ft.Text("❌ Close", size=14, color=self.theme["price_red"], weight="bold"), on_click=lambda _: self.close_sell_dialog(), padding=8, border_radius=8, ink=True)
        ])
        
        def create_category_card(icon, title_en, title_my, cat_id):
            is_selected = (self.temp_selected_cat == cat_id)
            current_bg = "#374151" if is_selected else card_bg
            border_col = accent if is_selected else "#4A5568"
            
            radio_btn = ft.Container(width=20, height=20, border_radius=10, border=ft.border.all(2, accent if is_selected else "#9CA3AF"), bgcolor=accent if is_selected else "transparent", content=ft.Text("✔", size=12, color=bg_dark, weight="bold") if is_selected else None, alignment=ft.Alignment(0, 0))

            card_content = ft.Column([
                ft.Container(content=ft.Text(icon, size=32), width=50, height=50, bgcolor="#1A202C", border_radius=25, alignment=ft.Alignment(0, 0)), 
                ft.Text(title_en, size=13, weight="bold", color=text_main),
                ft.Text(title_my, size=11, color=text_muted)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4)

            card = ft.Container(
                content=ft.Stack([ft.Container(content=card_content, alignment=ft.Alignment(0, 0), expand=True), ft.Container(content=radio_btn, top=8, right=8)]),
                width=140, height=140, bgcolor=current_bg, border_radius=16, border=ft.border.all(2, border_col), padding=10, ink=True, on_click=lambda ev: on_cat_click(ev, cat_id), shadow=ft.BoxShadow(blur_radius=12 if is_selected else 4, color=f"{accent}40" if is_selected else "#00000040", offset=ft.Offset(0, 4))
            )
            def on_hover(e):
                card.scale = 1.05 if e.data == "true" else 1.0
                card.update()
            card.on_hover = on_hover
            return card

        row_1 = ft.Row([create_category_card("🚗", "Cars", "Kereta", "Car"), create_category_card("🏍️", "Motorcycles", "Motosikal", "Motorcycle"), create_category_card("📦", "General", "Umum", "SecondHand")], alignment=ft.MainAxisAlignment.CENTER, spacing=15)
        row_2 = ft.Row([create_category_card("💼", "Jobs", "Pekerjaan", "Job"), create_category_card("🪪", "Name Cards", "Kad Nama", "Name Card")], alignment=ft.MainAxisAlignment.CENTER, spacing=15)

        can_continue = self.temp_selected_cat is not None
        continue_btn = ft.Container(content=ft.Text("Continue / Teruskan", color=bg_dark if can_continue else text_muted, weight="bold", size=16), bgcolor=accent if can_continue else "#4A5568", padding=ft.padding.symmetric(vertical=15), border_radius=30, expand=True, alignment=ft.Alignment(0, 0), ink=can_continue, on_click=handle_continue, shadow=ft.BoxShadow(blur_radius=8, color=f"{accent}40" if can_continue else "transparent", offset=ft.Offset(0, 4)))

        self.sell_dialog.content = ft.Container(width=650, height=600, bgcolor=bg_dark, padding=30, content=ft.Column([
            header_row, ft.Container(height=20), ft.Column([row_1, row_2], spacing=15, horizontal_alignment=ft.CrossAxisAlignment.CENTER), ft.Container(height=30), ft.Row([continue_btn])
        ], spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True))
        
        if is_initial_open: self.sell_dialog.open = True; self.main_page.update()
        else: self.sell_dialog.update()

    def show_step_routing_loading(self):
        self.sell_dialog.bgcolor = "#1E222A" 
        self.sell_dialog.content = ft.Container(width=650, height=600, bgcolor="#1E222A", content=ft.Column([ft.Container(height=80), ft.ProgressRing(color=self.theme["accent_yellow"], stroke_width=6, width=60, height=60), ft.Container(height=25), ft.Text("Verifying Seller Profile...", size=20, weight="bold", color="#FFFFFF")], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        self.sell_dialog.update()
        self.main_page.run_task(self.simulate_smart_routing)

    async def simulate_smart_routing(self):
        try:
            await asyncio.sleep(1.0) 
            if not self.sell_dialog.open: return
            
            if self.is_registered_seller or (self.saved_seller_profile and self.saved_seller_profile.get("name")):
                self.is_registered_seller = True
                if self.saved_seller_profile: self.sell_user_type = self.saved_seller_profile.get("type", "Normal User")
                self.check_and_show_step_4() 
            else:
                self.temp_selected_user_type = None
                self.show_step_2_user_type()
        except:
            self.show_error_message("⚠️ Routing Error."); self.close_sell_dialog()

    def show_step_2_user_type(self):
        self.sell_dialog.bgcolor = "#1E222A"; bg_dark = "#1E222A"; card_bg = "#2D3748"; text_main = "#FFFFFF"; text_muted = "#9CA3AF"; accent = self.theme["accent_yellow"]

        def on_user_click(e, utype): self.temp_selected_user_type = utype; self.show_step_2_user_type() 
        def handle_continue(e):
            if self.temp_selected_user_type: self.sell_user_type = self.temp_selected_user_type; self.show_step_3_owner_setup()

        def user_card(icon, title_en, title_my, desc_en, sys_title=""):
            is_selected = (self.temp_selected_user_type == sys_title)
            current_bg = "#374151" if is_selected else card_bg
            border_col = accent if is_selected else "#4A5568"
            radio_btn = ft.Container(width=24, height=24, border_radius=12, border=ft.border.all(2, accent if is_selected else "#9CA3AF"), bgcolor=accent if is_selected else "transparent", content=ft.Text("✔", size=14, color=bg_dark, weight="bold") if is_selected else None, alignment=ft.Alignment(0, 0))
            
            card_content = ft.Column([ft.Text(icon, size=60), ft.Text(title_en, size=18, weight="bold", color=text_main), ft.Text(title_my, size=14, weight="bold", color=text_muted), ft.Container(height=5), ft.Text(desc_en, size=12, color=text_muted, text_align=ft.TextAlign.CENTER)], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            
            card = ft.Container(content=ft.Stack([ft.Container(content=card_content, alignment=ft.Alignment(0, 0), expand=True), ft.Container(content=radio_btn, top=10, right=10)]), width=280, height=260, padding=20, bgcolor=current_bg, border=ft.border.all(2, border_col), border_radius=16, ink=True, shadow=ft.BoxShadow(blur_radius=12 if is_selected else 4, color=f"{accent}40" if is_selected else "#00000040", offset=ft.Offset(0, 4)), on_click=lambda e: on_user_click(e, sys_title))
            def on_hover(e): card.scale = 1.05 if e.data == "true" else 1.0; card.update()
            card.on_hover = on_hover
            return card

        header_row = ft.Row([ft.Container(content=ft.Text("⬅ Back", weight="bold", color=text_muted), padding=8, ink=True, on_click=lambda e: self.show_step_1_category(is_initial_open=False)), ft.Container(expand=True), ft.Text("Step 2/3 | Langkah 2", color=accent, weight="bold", size=14), ft.Container(expand=True), ft.Container(content=ft.Text("❌ Close", size=14, color=self.theme["price_red"], weight="bold"), on_click=lambda _: self.close_sell_dialog(), padding=8, border_radius=8, ink=True)])

        can_continue = self.temp_selected_user_type is not None
        continue_btn = ft.Container(content=ft.Text("Continue / Teruskan", color=bg_dark if can_continue else text_muted, weight="bold", size=16), bgcolor=accent if can_continue else "#4A5568", padding=ft.padding.symmetric(vertical=15), border_radius=30, expand=True, alignment=ft.Alignment(0, 0), ink=can_continue, on_click=handle_continue, shadow=ft.BoxShadow(blur_radius=8, color=f"{accent}40" if can_continue else "transparent", offset=ft.Offset(0, 4)))

        self.sell_dialog.content = ft.Container(width=700, height=600, padding=30, bgcolor=bg_dark, content=ft.Column([
            header_row, ft.Container(height=10), ft.Text("Are you selling as a... / Anda menjual sebagai...", size=24, weight="bold", color=text_main, text_align=ft.TextAlign.CENTER), ft.Container(height=20),
            ft.Row([user_card("👤", "Normal User", "Pengguna Biasa", "Penjual Biasa (Max 3)", "Normal User"), user_card("🏪", "Dealer", "Pengedar", "Akaun Disahkan (Unlimited)", "Dealer")], alignment=ft.MainAxisAlignment.CENTER, spacing=30),
            ft.Container(height=30), ft.Row([continue_btn])
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True))
        self.sell_dialog.update()

    def show_step_3_owner_setup(self):
        self.sell_dialog.bgcolor = "#1E222A" 
        bg_dark = "#1E222A"
        card_bg = "#2D3748"
        text_main = "#FFFFFF"
        text_muted = "#9CA3AF"
        accent = self.theme["accent_yellow"]

        header_row = ft.Row([
            ft.Container(content=ft.Text("⬅ Back", weight="bold", color=text_muted), padding=8, ink=True, on_click=lambda e: self.show_step_2_user_type()),
            ft.Container(expand=True), 
            ft.Text("Step 3/3 | Langkah 3", color=accent, weight="bold", size=14),
            ft.Container(expand=True), 
            ft.Container(content=ft.Text("❌ Close", size=14, color=self.theme["price_red"], weight="bold"), on_click=lambda _: self.close_sell_dialog(), padding=8, border_radius=8, ink=True)
        ])

        progress_bar = ft.Container(
            content=ft.Row([
                ft.Container(expand=1, height=4, bgcolor=accent, border_radius=2),
                ft.Container(expand=1, height=4, bgcolor=accent, border_radius=2),
                ft.Container(expand=1, height=4, bgcolor=accent, border_radius=2),
            ], spacing=5),
            margin=ft.margin.only(bottom=15)
        )
        
        bold_text_style = ft.TextStyle(color=text_main, weight="bold")
        hint_style = ft.TextStyle(color=text_muted)
        label_style = ft.TextStyle(color=accent, weight="bold")
        
        name_field = ft.TextField(label="Owner Name / Nama Pemilik", value=self.saved_seller_profile.get("name", ""), hint_text="e.g., Ahmad Abdullah", text_style=bold_text_style, label_style=label_style, hint_style=hint_style, border_color="#4A5568", color=text_main, height=50, expand=True)
        phone_field = ft.TextField(label="Contact No. / No. Telefon", value=self.saved_seller_profile.get("phone", ""), hint_text="e.g., 0123456789", keyboard_type=ft.KeyboardType.PHONE, text_style=bold_text_style, label_style=label_style, hint_style=hint_style, border_color="#4A5568", color=text_main, height=50, expand=True)
        email_field = ft.TextField(label="Email / E-mel", value=self.saved_seller_profile.get("email", ""), hint_text="e.g., ahmad@email.com", text_style=bold_text_style, label_style=label_style, hint_style=hint_style, border_color="#4A5568", color=text_main, height=50, expand=True)

        row1 = ft.Row([name_field, phone_field], spacing=15)
        row2 = ft.Row([email_field], spacing=15)

        owner_card = ft.Container(
            content=ft.Column([
                ft.Text("👤 OWNER DETAILS / BUTIRAN PEMILIK", size=14, weight="bold", color=accent),
                ft.Divider(height=5, color="#4A5568"),
                row1,
                ft.Container(height=5),
                row2,
            ], spacing=5, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            padding=15, border=ft.border.all(2, "#4A5568"), border_radius=8, bgcolor=card_bg
        )

        dealer_card = None
        normal_user_card = None
        
        if self.sell_user_type == "Dealer":
            ic_field = ft.TextField(label="IC / Passport Number", hint_text="e.g., 900101-01-1234", text_style=bold_text_style, label_style=label_style, hint_style=hint_style, border_color="#4A5568", color=text_main, height=50, expand=True)
            ssm_field = ft.TextField(label="SSM Number", hint_text="e.g., 202301012345", text_style=bold_text_style, label_style=label_style, hint_style=hint_style, border_color="#4A5568", color=text_main, height=50, expand=True)
            bank_info_field = ft.TextField(label="Bank Account Name & Number", hint_text="e.g., Maybank 1122-3344", text_style=bold_text_style, label_style=label_style, hint_style=hint_style, border_color="#4A5568", color=text_main, height=50)

            # 🌟 REAL FILE UPLOAD LOGIC (100% FIXED for Older Flet Versions) 🌟
            if not hasattr(self, 'sell_file_picker'):
                self.sell_file_picker = ft.FilePicker()
                self.main_page.overlay.append(self.sell_file_picker)
                
                def on_dialog_result(e):
                    if hasattr(e, "files") and e.files and len(e.files) > 0 and hasattr(self, 'current_upload_target'):
                        target = self.current_upload_target
                        if target and target.get("img") and target.get("btn"):
                            target["img"].src = e.files[0].path
                            target["img"].visible = True
                            target["btn"].text = "Uploaded ✅"
                            target["btn"].bgcolor = self.theme["success_green"]
                            target["btn"].color = self.theme["clean_white"]
                            self.sell_dialog.update()
                            
                self.sell_file_picker.on_result = on_dialog_result
                self.main_page.update()

            def create_upload_section(title):
                preview_img = ft.Image(src="", width=120, height=120, fit="cover", visible=False, border_radius=8)
                preview_placeholder = ft.Container(
                    content=ft.Text("📷", size=40), 
                    width=120, height=120, border=ft.border.all(2, "#4A5568"), border_radius=8,
                    alignment=ft.Alignment(0, 0), bgcolor="#1A202C"
                )
                preview_stack = ft.Stack([preview_placeholder, preview_img], width=120, height=120)

                def on_upload_click(e):
                    self.current_upload_target = {"btn": e.control, "img": preview_img}
                    self.sell_file_picker.pick_files(allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)

                btn = ft.ElevatedButton(f"📄 {title}", bgcolor="#4A5568", color=text_main, on_click=on_upload_click, width=140)
                return ft.Column([btn, preview_stack], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10)

            ic_section = create_upload_section("IC Copy")
            ssm_section = create_upload_section("SSM")
            bank_section = create_upload_section("Bank Statement")

            upload_row = ft.Row([ic_section, ssm_section, bank_section], spacing=30, alignment=ft.MainAxisAlignment.START)

            dealer_cat_checkboxes = [
                ft.Container(content=ft.Checkbox(label=c, label_style=ft.TextStyle(color=text_muted)), width=200) 
                for c in self.all_categories.keys()
            ]
            products_to_sell_section = ft.Row(dealer_cat_checkboxes, wrap=True, spacing=10, run_spacing=5)

            inventory_group = ft.RadioGroup(content=ft.Row([
                ft.Radio(value="1-10", label="1-10"),
                ft.Radio(value="11-50", label="11-50"),
                ft.Radio(value="51-200", label="51-200"),
                ft.Radio(value="200+", label="200+"),
            ]))

            d_rule1 = ft.Checkbox(label="I confirm items are legally acquired (No stolen goods).", label_style=ft.TextStyle(color=text_muted))
            d_rule2 = ft.Checkbox(label="I agree to provide refunds/returns for major unlisted defects.", label_style=ft.TextStyle(color=text_muted))
            d_rule3 = ft.Checkbox(label="I accept permanent ban for false info or scams.", label_style=ft.TextStyle(color=text_muted))

            dealer_card = ft.Container(
                content=ft.Column([
                    ft.Text("🏢 1. BUSINESS VERIFICATION", size=14, weight="bold", color=accent),
                    ft.Divider(height=5, color="#4A5568"),
                    ft.Row([ic_field, ssm_field], spacing=10),
                    bank_info_field,
                    ft.Container(height=10),
                    upload_row, 
                    
                    ft.Container(height=15),
                    ft.Text("📦 2. PRODUCTS TO SELL", size=14, weight="bold", color=accent),
                    ft.Divider(height=5, color="#4A5568"),
                    products_to_sell_section, 

                    ft.Container(height=15),
                    ft.Text("📊 3. LISTING & INVENTORY SPACE", size=14, weight="bold", color=accent),
                    ft.Divider(height=5, color="#4A5568"),
                    inventory_group,

                    ft.Container(height=15),
                    ft.Text("🤝 4. BUSINESS AGREEMENT", size=14, weight="bold", color=accent),
                    ft.Divider(height=5, color="#4A5568"),
                    d_rule1, d_rule2, d_rule3
                ], spacing=5, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                padding=20, border=ft.border.all(2, "#4A5568"), border_radius=8, bgcolor=card_bg
            )
            
            self._d_rule1 = d_rule1; self._d_rule2 = d_rule2; self._d_rule3 = d_rule3
            self._inventory_group = inventory_group; self._ssm_field = ssm_field
            self._ic_field = ic_field; self._bank_info_field = bank_info_field

        else:
            nu_rule1 = ft.Checkbox(label="The item is my own legal property - not stolen, fake, or borrowed.", label_style=ft.TextStyle(color=text_muted))
            nu_rule2 = ft.Checkbox(label="I will not ask for any advance payment from buyers through this platform.", label_style=ft.TextStyle(color=text_muted))
            nu_rule3 = ft.Checkbox(label="I will not sell more than 3 items per month (to prevent fake individual sellers).", label_style=ft.TextStyle(color=text_muted))
            nu_rule4 = ft.Checkbox(label="I understand the platform is only a middle person. I take full responsibility.", label_style=ft.TextStyle(color=text_muted))

            normal_user_card = ft.Container(
                content=ft.Column([
                    ft.Text("🛡️ ANTI-SCAM AGREEMENT", size=14, weight="bold", color=accent),
                    ft.Divider(height=5, color="#4A5568"),
                    nu_rule1, nu_rule2, nu_rule3, nu_rule4
                ], spacing=5, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                padding=15, border=ft.border.all(2, "#4A5568"), border_radius=8, bgcolor=card_bg
            )
            
            self._nu_rule1 = nu_rule1; self._nu_rule2 = nu_rule2; self._nu_rule3 = nu_rule3; self._nu_rule4 = nu_rule4

        disclaimer_note = ft.Container(
            content=ft.Text(
                "Note: As a middle person, we only help list your item. All disputes after sale must be handled between you and the buyer.",
                size=11, color=text_muted, italic=True, text_align=ft.TextAlign.CENTER
            ), margin=ft.margin.only(top=10)
        )

        def show_success_popup():
            def on_continue_click(e):
                success_dialog.open = False
                self.main_page.update()
                self.check_and_show_step_4()

            success_dialog = ft.AlertDialog(
                modal=True,
                bgcolor="#2D3748",
                shape=ft.RoundedRectangleBorder(radius=16),
                title=ft.Row([ft.Text("✅ Profile Verified!", color=accent, weight="bold", size=20)]),
                content=ft.Container(
                    width=450,
                    content=ft.Column([
                        ft.Text("Thank you for providing your details. Your seller profile is now successfully saved and secured.", color=text_main, size=15),
                        ft.Container(height=10),
                        ft.Text("You can now proceed to list your items on ZIG ZAG anytime.", color=text_muted, size=13, italic=True),
                    ], tight=True)
                ),
                actions=[
                    ft.ElevatedButton(
                        content=ft.Text("Close & Continue", weight="bold"), 
                        bgcolor=accent, color=bg_dark, 
                        on_click=on_continue_click,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))
                    )
                ],
                actions_alignment=ft.MainAxisAlignment.END,
                content_padding=ft.padding.all(20)
            )
            self.main_page.overlay.append(success_dialog)
            success_dialog.open = True
            self.main_page.update()

        def handle_profile_save(e):
            if len(name_field.value.strip()) < 3:
                self.show_error_message("❌ Name must be at least 3 characters.")
                return
            if not phone_field.value.strip().isdigit() or len(phone_field.value.strip()) < 9:
                self.show_error_message("❌ Please enter a valid numeric phone number.")
                return
            if "@" not in email_field.value or "." not in email_field.value:
                self.show_error_message("❌ Please enter a valid email address.")
                return
            
            if self.sell_user_type == "Dealer":
                if not self._ssm_field.value.strip() or not self._ic_field.value.strip() or not self._bank_info_field.value.strip():
                    self.show_error_message("❌ Please fill in all Business Information (IC, SSM, Bank).")
                    return
                if not self._inventory_group.value:
                    self.show_error_message("❌ Please select your Listing & Inventory space.")
                    return
                if not self._d_rule1.value or not self._d_rule2.value or not self._d_rule3.value:
                    self.show_error_message("❌ You must agree to all Business Agreements.")
                    return
            else:
                if not self._nu_rule1.value or not self._nu_rule2.value or not self._nu_rule3.value or not self._nu_rule4.value:
                    self.show_error_message("❌ You must agree to all Anti-Scam Rules to continue.")
                    return
            
            try:
                self.saved_seller_profile.update({
                    "name": name_field.value.strip(),
                    "phone": phone_field.value.strip(),
                    "email": email_field.value.strip(),
                    "type": self.sell_user_type
                })
                if self.sell_user_type == "Dealer":
                    self.saved_seller_profile["ssm"] = self._ssm_field.value.strip()
                    
            except Exception as store_err:
                import logging
                logging.error(f"Memory Save Error: {store_err}")
                
            self.is_registered_seller = True 
            show_success_popup()

        form_content = ft.Column([
            ft.Text("Seller Profile / Profil Penjual", size=26, weight="bold", color=text_main, text_align=ft.TextAlign.CENTER),
            ft.Text("Fill your details once / Isikan butiran anda sekali sahaja", size=13, color=text_muted, weight="bold", text_align=ft.TextAlign.CENTER), 
            ft.Container(height=5),
            owner_card
        ], spacing=5, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

        if dealer_card:
            form_content.controls.append(ft.Container(height=10))
            form_content.controls.append(dealer_card)
        elif normal_user_card:
            form_content.controls.append(ft.Container(height=10))
            form_content.controls.append(normal_user_card)

        form_content.controls.append(ft.Container(height=15))
        
        save_btn_container = ft.Container(
            content=ft.ElevatedButton(
                content=ft.Text("SAVE & CONTINUE / SIMPAN & TERUSKAN", weight="bold", color=bg_dark),
                bgcolor=accent, 
                width=400, height=50, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=30)), 
                on_click=handle_profile_save
            ), alignment=ft.Alignment(0, 0)
        )
        form_content.controls.append(save_btn_container)
        form_content.controls.append(ft.Divider(height=10, color="#4A5568"))
        form_content.controls.append(disclaimer_note)

        centered_form_wrapper = ft.Container(
            content=form_content,
            width=850, 
            padding=20, alignment=ft.Alignment(0, 0)
        )

        self.sell_dialog.content = ft.Container(
            width=900, 
            height=750, 
            padding=30, bgcolor=bg_dark,
            content=ft.Column([
                header_row, progress_bar,
                ft.Container(height=10),
                ft.Container(content=centered_form_wrapper, expand=True, alignment=ft.Alignment(0, 0), padding=ft.padding.only(right=15)) 
            ], tight=True, scroll=ft.ScrollMode.AUTO)
        )
        self.sell_dialog.update()

    # ==========================================
    # 🌟 BRIDGE LOGIC: AUTO-FILL TO FORM (UPDATE)
    # ==========================================
    def get_category_specific_form(self):
        self.current_external_form = None
        try:
            if self.sell_category == "Car": self.current_external_form = CarForm()
            elif self.sell_category == "Motorcycle": self.current_external_form = MotorcycleForm()
            elif self.sell_category == "Job": self.current_external_form = JobRequestForm() 
            elif self.sell_category == "Name Card": self.current_external_form = NameCardForm()
            else: self.current_external_form = GeneralItemsForm()
            
            # 🌟 SMART AUTO-FILL MAGIC (Bridge)
            if self.saved_seller_profile and self.current_external_form:
                if hasattr(self.current_external_form, "prefill_owner_details"):
                    self.current_external_form.prefill_owner_details(self.saved_seller_profile)
                else:
                    def auto_fill_fields(ctrl):
                        if not ctrl: return
                        if isinstance(ctrl, ft.TextField):
                            lbl = str(getattr(ctrl, 'label', '') or getattr(ctrl, 'hint_text', '')).lower()
                            if "name" in lbl and not ctrl.value: 
                                ctrl.value = self.saved_seller_profile.get("name", "")
                            elif ("phone" in lbl or "contact" in lbl or "number" in lbl) and not ctrl.value: 
                                ctrl.value = self.saved_seller_profile.get("phone", "")
                            elif "email" in lbl and not ctrl.value: 
                                ctrl.value = self.saved_seller_profile.get("email", "")
                        if hasattr(ctrl, "controls") and ctrl.controls:
                            for c in ctrl.controls: auto_fill_fields(c)
                        if hasattr(ctrl, "content") and ctrl.content:
                            auto_fill_fields(ctrl.content)
                    auto_fill_fields(self.current_external_form)

            if hasattr(self.current_external_form, 'expand'): self.current_external_form.expand = True
            return self.current_external_form
        except Exception as e:
            return ft.Container(content=ft.Text(f"⚠️ Error loading form: {str(e)}", color="white", weight="bold"), padding=20, bgcolor="red", border_radius=8)

    def check_and_show_step_4(self):
        if self.sell_user_type == "Normal User":
            user_phone = self.saved_seller_profile.get("phone", "") if self.saved_seller_profile else ""
            count = 0
            if user_phone:
                for item in self.all_ui_items:
                    raw = item.get("raw_data", {})
                    if str(raw.get("phone", "")) == str(user_phone): count += 1
            if count >= 3:
                self.show_limit_reached_alert()
                return
        self.show_step_4_form()

    def show_limit_reached_alert(self):
        self.sell_dialog.bgcolor = "#1E222A"; bg_dark = "#1E222A"; accent = self.theme["accent_yellow"]
        self.sell_dialog.content = ft.Container(width=500, padding=30, bgcolor=bg_dark, border_radius=16, content=ft.Column([
            ft.Text("⚠️ Limit Reached!", size=22, weight="bold", color=self.theme["price_red"], text_align=ft.TextAlign.CENTER),
            ft.Container(height=10), ft.Text("You have reached the max limit of 3 items.", size=13, color="white", text_align=ft.TextAlign.CENTER, weight="bold"), ft.Container(height=20),
            ft.ElevatedButton(content=ft.Text("💬 Contact Admin", weight="bold", color="white"), bgcolor=self.theme["primary_blue"], width=400, height=45, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)), on_click=lambda _: self.close_sell_dialog()),
            ft.Container(height=15), ft.TextButton("Cancel", style=ft.ButtonStyle(color="white70"), on_click=lambda _: self.close_sell_dialog())
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True))
        self.sell_dialog.update()

    def show_step_4_form(self):
        self.sell_dialog.bgcolor = self.theme["clean_white"]
        self.sell_dialog.content_padding = 0
        external_form_ui = self.get_category_specific_form()
        scrollable_step4 = ft.Column([external_form_ui], spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)

        self.sell_dialog.content = ft.Container(expand=True, padding=ft.padding.only(top=10, left=30, right=30, bottom=20), bgcolor=self.theme["clean_white"], content=ft.Column([
            ft.Row([ft.Container(expand=True), ft.Container(content=ft.Text("❌ Close", weight="bold", color=self.theme["price_red"]), padding=10, border_radius=8, ink=True, on_click=lambda _: self.close_sell_dialog())]),
            ft.Container(content=scrollable_step4, expand=True) 
        ], expand=True))
        self.sell_dialog.update() 

    def handle_form_submit(self, e):
        collected_data = {}
        if self.current_external_form and hasattr(self.current_external_form, 'get_data'):
            collected_data = self.current_external_form.get_data()

        collected_data.update({
            "seller_name": self.saved_seller_profile.get("name", "Unknown"),
            "phone": self.saved_seller_profile.get("phone", ""),
            "seller_type": self.sell_user_type,
            "upload_date": time.strftime("%Y-%m-%d %H:%M:%S")
        })

        try: db_manager.add_listing(self.sell_category, collected_data)
        except: self.show_error_message("⚠️ Failed to save listing.")
        
        self.close_sell_dialog()
        self.show_success_message("🚀 Your listing is live successfully!")
        self.load_initial_data() 

    def close_sell_dialog(self):
        self.sell_dialog.open = False
        self.main_page.update()