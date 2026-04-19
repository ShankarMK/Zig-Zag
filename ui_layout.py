import flet as ft

def build_dashboard_header(ui_context):
    """ZIG-ZAG Header with Home Button, Dynamic Fav Icon, and Fixed Dropdown"""
    theme = ui_context.theme
    
    logo_section = ft.Row([
        ft.Row([
            ft.Container(content=ft.Text("ZIG", size=24, weight="bold", color="#1A1A1A"), bgcolor=theme["accent_yellow"], padding=ft.padding.symmetric(horizontal=8, vertical=2), border_radius=5),
            ft.Container(content=ft.Text("ZAG", size=24, weight="bold", color="white"), bgcolor=theme["primary_blue"], padding=ft.padding.symmetric(horizontal=8, vertical=2), border_radius=5)
        ], spacing=2),
        ft.Text("Buy Smart. Sell Fast.", size=13, color="#1A1A1A", weight="bold")
    ], spacing=15)

    # 🌟 1. HOME BUTTON ADDED BACK
    home_button = ft.Container(
        content=ft.Text("🏠", size=18),
        bgcolor=theme["primary_blue"], width=40, height=40, border_radius=20, 
        alignment=ft.Alignment(0, 0), ink=True, on_click=ui_context.go_home, tooltip="Home"
    )
    
    left_section = ft.Row([logo_section, ft.Container(width=10), home_button])
    
    # 🌟 2. FAVOURITE LOGO ONLY (Dynamic: Heart outline first)
    fav_icon_str = "❤️" if ui_context.favourite_count > 0 else "🤍"
    
    ui_context.header_fav_button = ft.Container(
        content=ft.Text(fav_icon_str, size=20),
        on_click=ui_context.show_favourites,
        padding=10, tooltip="Favourites", ink=True, border_radius=25
    )
    
    search_field = ft.TextField(
        hint_text="Search for cars, phones, jobs...", 
        prefix=ft.Container(content=ft.Text("🔍", size=16), padding=10),
        border_radius=30, border_color=theme["border_gray"], bgcolor="white",
        color="#1A1A1A", height=45, expand=True, on_change=lambda e: ui_context.handle_realtime_search()
    )

    user_name = ui_context.user_email.split('@')[0].capitalize() if ui_context.user_email else "User"
    user_trigger = ft.Container(
        content=ft.Row([
            ft.Text("👤", size=16), 
            ft.Text(f"Hi, {user_name}", weight="bold", color="#1A1A1A"),
            ft.Text("▼", size=10, color="#1A1A1A")
        ]),
        padding=ft.padding.symmetric(horizontal=12, vertical=6), 
        border_radius=20, bgcolor=theme["hover_gray"], ink=True
    )
    
    # 🌟 3. DROPDOWN POSITION FIX (Opens under the button)
    kwargs = {"bgcolor": "white"}
    if hasattr(ft, "PopupMenuPosition"):
        kwargs["menu_position"] = ft.PopupMenuPosition.UNDER

    user_menu = ft.PopupMenuButton(
        content=user_trigger,
        items=[
            ft.PopupMenuItem(content=ft.Row([ft.Text("⚙️", size=16), ft.Text("Admin Panel", weight="bold", color="#1A1A1A")]), on_click=lambda _: ui_context.open_admin_safe()),
            ft.PopupMenuItem(content=ft.Row([ft.Text("🚪", size=16), ft.Text("Logout", weight="bold", color="red")]), on_click=lambda _: ui_context.handle_logout()),
        ],
        **kwargs
    )
    
    sell_button = ft.ElevatedButton(
        content=ft.Row([ft.Text("➕", size=14, color="white"), ft.Text("SELL", size=13, weight="bold", color="white")], spacing=4),
        bgcolor=theme["primary_blue"], style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=30)), on_click=ui_context.open_sell_category_picker
    )
    
    search_row = ft.Row([ft.Container(width=10), search_field, ui_context.header_fav_button], expand=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)
    right_actions = ft.Row([user_menu, sell_button], spacing=15, vertical_alignment=ft.CrossAxisAlignment.CENTER)
    
    return ft.Container(
        bgcolor="white", height=75, padding=ft.padding.symmetric(horizontal=24, vertical=10),
        shadow=ft.BoxShadow(blur_radius=8, color="#00000015", offset=ft.Offset(0, 2)),
        content=ft.Row([left_section, search_row, right_actions], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER)
    )

def build_horizontal_navbar(ui_context):
    theme = ui_context.theme
    nav_row = ft.Row(spacing=0, expand=True, vertical_alignment=ft.CrossAxisAlignment.START)
    total_items = len(ui_context.all_categories)
    
    # 🌟 3. DROPDOWN POSITION FIX FOR CATEGORIES
    kwargs = {"bgcolor": "white"}
    if hasattr(ft, "PopupMenuPosition"):
        kwargs["menu_position"] = ft.PopupMenuPosition.UNDER

    for idx, (cat_name, cat_data) in enumerate(ui_context.all_categories.items()):
        icon_content = ft.Image(src=cat_data["image"], width=60, height=60, fit="contain") if cat_data.get("image") else ft.Text(cat_data["icon"], size=28)
        
        trigger_content = ft.Column([
            icon_content, 
            ft.Text(cat_name, color="#1A1A1A", weight="bold", size=11, text_align="center")
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6)

        pop_items = [ft.PopupMenuItem(content=ft.Text(s, size=12, weight="bold", color="#1A1A1A"), on_click=lambda e, c=cat_name, sub=s: ui_context.select_sub_category(c, sub)) for s in cat_data["subs"]]
        
        menu_btn = ft.PopupMenuButton(content=trigger_content, items=pop_items, **kwargs)
        
        final_container = ft.Container(
            content=menu_btn,
            height=125, alignment=ft.Alignment(0, 0), 
            border=ft.border.only(right=ft.BorderSide(1, theme["border_gray"])) if idx < total_items - 1 else None
        )
        
        nav_row.controls.append(ft.Container(content=final_container, expand=True, bgcolor="transparent"))
        
    return ft.Container(height=125, border=ft.border.all(1, theme["border_gray"]), border_radius=8, bgcolor="white", content=nav_row)