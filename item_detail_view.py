import flet as ft
import webbrowser
import time
import threading
import asyncio
import logging
from ads_manager import get_ad_banner 

from profile_manager import get_name_card_box
import db_manager 

def get_professional_detail_view(item, theme, on_back, on_chat, on_call, on_fav, on_share):
    """
    Returns a professional, Wallapop/Mudah style detail view container.
    """
    # ---------- Image Gallery ----------
    images = item.get("images", [])
    if not images:
        single_img = item.get("image", "")
        if single_img:
            images = [single_img]
        else:
            images = [f"https://picsum.photos/600/400?random={item.get('token', '0')}"]
    
    while len(images) < 4:
        images.append(f"https://picsum.photos/600/400?random={len(images) + 10}")

    main_image = ft.Container(
        content=ft.Image(src=images[0], width=600, height=400, fit="contain", error_content=ft.Text("📷 No Image", size=20)),
        border_radius=12,
        bgcolor=theme["hover_gray"],
        alignment=ft.Alignment(0, 0) 
    )
    
    thumb_row = ft.Row([], spacing=10)
    
    def change_main_image(e, img_src, idx):
        main_image.content.src = img_src
        main_image.update()
        for i, thumb in enumerate(thumb_row.controls):
            thumb.border = ft.border.all(2, theme["primary_blue"] if i == idx else theme["border_gray"])
        thumb_row.update()

    if len(images) > 1:
        for idx, img in enumerate(images[:4]):
            thumb = ft.Container(
                content=ft.Image(src=img, width=80, height=80, fit="cover"),
                border_radius=8,
                border=ft.border.all(2, theme["primary_blue"] if idx == 0 else theme["border_gray"]),
                ink=True,
                on_click=lambda e, i=img, index=idx: change_main_image(e, i, index)
            )
            thumb_row.controls.append(thumb)
    
    # ---------- Seller Info Card ----------
    seller_name = item.get("seller", "Unknown")
    seller_type = item.get("seller_type", "Normal User")
    
    seller_avatar = ft.CircleAvatar(
        content=ft.Text(seller_name[0].upper(), size=24, weight="bold", color=theme["clean_white"]),
        bgcolor=theme["primary_blue"],
        radius=30
    )
    
    seller_card = ft.Container(
        content=ft.Column([
            ft.Row([
                seller_avatar, 
                ft.Column([
                    ft.Text(seller_name, weight="bold", size=18, color=theme["dark_gray"]),
                    ft.Text(f"{seller_type} • Joined 2024", size=13, color="gray"),
                ], spacing=2)
            ], spacing=15),
            ft.Divider(color=theme["border_gray"]),
            ft.Row([
                ft.Icon("check_circle", color=theme["success_green"], size=18),
                ft.Text("Verified Phone", size=13, color="gray", weight="bold"),
                ft.Container(width=20),
                ft.Icon("star", color=theme["accent_yellow"], size=18),
                ft.Text("4.8 (124 reviews)", size=13, color="gray", weight="bold"),
            ], spacing=5),
        ], spacing=10),
        padding=20,
        border=ft.border.all(1, theme["border_gray"]),
        border_radius=12,
        bgcolor=theme["clean_white"],
        shadow=ft.BoxShadow(blur_radius=8, color=theme["shadow_light"], offset=ft.Offset(0, 4))
    )
    
    # ---------- 🌟 LIVE BUTTON FUNCTIONS ----------
    async def on_whatsapp_click(e):
        raw_phone = item.get("raw_data", {}).get("phone", item.get("seller_phone", ""))
        clean_phone = "".join(filter(str.isdigit, str(raw_phone)))
        
        if clean_phone:
            if clean_phone.startswith("0"): clean_phone = "60" + clean_phone[1:]
            elif not clean_phone.startswith("60"): clean_phone = "60" + clean_phone
            
            title = item.get("title", "Item")
            wa_url = f"https://wa.me/{clean_phone}?text=Hi, I saw your listing ({title}) on ZIG ZAG."
            await e.page.launch_url(wa_url)
        else:
            e.page.snack_bar = ft.SnackBar(content=ft.Text("⚠️ No phone number provided by seller."), bgcolor=theme["price_red"])
            e.page.snack_bar.open = True
            e.page.update()

    async def on_share_click(e):
        title = item.get("title", "Item")
        try:
            await e.page.clipboard.set(f"Check out this {title} on ZIG ZAG!")
            e.page.snack_bar = ft.SnackBar(content=ft.Text("🔗 Link copied to clipboard!"), bgcolor=theme["success_green"])
            e.page.snack_bar.open = True
            e.page.update()
        except Exception as ex:
            logging.error(f"Clipboard error: {ex}")
            e.page.snack_bar = ft.SnackBar(content=ft.Text(f"⚠️ Share Error: {ex}"), bgcolor=theme["price_red"])
            e.page.snack_bar.open = True
            e.page.update()

    # ---------- Action Buttons Layout ----------
    chat_btn = ft.ElevatedButton(
        content=ft.Text("💬 Chat with Seller", weight="bold", color=theme["clean_white"]), 
        bgcolor=theme["primary_blue"],
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
        height=45, expand=True,
        on_click=on_whatsapp_click 
    )
    share_btn = ft.OutlinedButton(
        content=ft.Text("🔗 Share", weight="bold", color=theme["brand_black"]), 
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), side=ft.BorderSide(1, theme["border_gray"])),
        height=45, width=120,
        on_click=on_share_click
    )
    
    whatsapp_btn = ft.ElevatedButton(
        content=ft.Text("🟢 WhatsApp", weight="bold", color=theme["clean_white"]), 
        bgcolor="#25D366",
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
        height=45, expand=True,
        on_click=on_whatsapp_click
    )
    fav_btn = ft.OutlinedButton(
        content=ft.Text("🤍 Save", weight="bold", color=theme["price_red"]), 
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), side=ft.BorderSide(1, theme["price_red"])),
        height=45, width=120,
        on_click=lambda e: on_fav(item, e.control)
    )
    
    # ---------- Data Extraction for Specs ----------
    raw_db = item.get("raw_data", {})
    
    salutation = raw_db.get("salutation", "").strip()
    raw_owner = raw_db.get("owner_name", raw_db.get("seller_name", item.get("seller", "Unknown"))).strip()
    
    if raw_owner.lower() not in ["", "unknown"]:
        if salutation:
            # 🌟 MASTER FIX: Removed any existing dots from salutation to avoid double dots (MR..)
            clean_salutation = salutation.replace(".", "").strip()
            owner_val = f"{clean_salutation.upper()}. {raw_owner.title()}"
        else:
            owner_val = raw_owner.upper()
    else:
        owner_val = "Unknown"
        
    color_val = raw_db.get("color", item.get("color", "N/A"))
    gearbox_val = raw_db.get("gearbox", raw_db.get("transmission", item.get("transmission", "N/A")))
    year_val = raw_db.get("mfg_year", raw_db.get("year", item.get("year", "N/A")))
    mileage_val = raw_db.get("mileage", item.get("mileage", "N/A"))
    posted_val = item.get("posted", "Just now")

    # ---------- Main Details Column ----------
    details_col = ft.Column([
        ft.Row([
            ft.Container(
                content=ft.Text(item.get("category", "Other"), size=13, color=theme["clean_white"], weight="bold"),
                bgcolor=theme["primary_blue"], padding=ft.padding.symmetric(horizontal=10, vertical=4), border_radius=6
            ),
            ft.Text(f"📍 {item.get('location', 'Malaysia')}", size=14, color=theme["brand_black"], weight="bold"),
        ], spacing=10),
        
        ft.Text(item.get("title", "Item"), size=32, weight="bold", color=theme["brand_black"]),
        
        ft.Text(f"RM {float(item.get('price', 0)):,.2f}", size=40, weight="bold", color=theme["price_red"]),
        
        ft.Divider(color=theme["border_gray"], height=30),
        
        ft.Text("Specifications", weight="bold", size=18, color=theme["brand_black"]),
        
        ft.Row([
            ft.Column([ft.Text("Owner", size=12, color="black"), ft.Text(owner_val, size=14, weight="bold", color=theme["brand_black"])], expand=1),
            ft.Column([ft.Text("Color", size=12, color="black"), ft.Text(color_val, size=14, weight="bold", color=theme["brand_black"])], expand=1),
            ft.Column([ft.Text("Gearbox", size=12, color="black"), ft.Text(gearbox_val, size=14, weight="bold", color=theme["brand_black"])], expand=1),
        ]),
        ft.Container(height=5),
        
        ft.Row([
            ft.Column([ft.Text("Year", size=12, color="black"), ft.Text(year_val, size=14, weight="bold", color=theme["brand_black"])], expand=1),
            ft.Column([ft.Text("Mileage", size=12, color="black"), ft.Text(f"{mileage_val} km", size=14, weight="bold", color=theme["brand_black"])], expand=1),
            ft.Column([ft.Text("Posted", size=12, color="black"), ft.Text(posted_val, size=14, weight="bold", color=theme["brand_black"])], expand=1),
        ]),
        
        ft.Divider(color=theme["border_gray"], height=30),
        
        ft.Text("Description", weight="bold", size=18, color=theme["brand_black"]),
        ft.Text(item.get("description", "No description available."), size=15, color=theme["brand_black"]),
        
        ft.Divider(color=theme["border_gray"], height=30),
        
        ft.Text("For more details contact owner:", size=13, color="black", weight="bold", italic=True),
        ft.Row([chat_btn, share_btn], spacing=10),
        ft.Row([whatsapp_btn, fav_btn], spacing=10)
        
    ], spacing=12, expand=True)
    
    # ---------- Combine Everything ----------
    top_row = ft.Row([
        ft.Container(content=ft.Column([main_image, thumb_row], spacing=15), width=600),
        ft.Container(content=details_col, expand=True, padding=ft.padding.only(left=20)),
    ], spacing=30, vertical_alignment=ft.CrossAxisAlignment.START)
    
    back_btn = ft.TextButton(
        content=ft.Text("← Back to Zig-Zag Listings", weight="bold"), 
        style=ft.ButtonStyle(color=theme["primary_blue"]),
        on_click=lambda e: on_back(e.control)
    )

    return ft.Container(
        expand=True, padding=40,
        bgcolor=theme["clean_white"],
        content=ft.Column([
            back_btn,
            ft.Container(height=10),
            top_row,
            ft.Container(height=30),
            seller_card,
        ], spacing=10, scroll=ft.ScrollMode.AUTO)
    )

# =====================================================================
# 🛠️ TESTING AREA (MOCK DATA & STANDALONE RUN)
# =====================================================================
def main(page: ft.Page):
    page.title = "Detail View Test - Zig-Zag"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#FFFFFF" 
    
    theme = {
        "primary_blue": "#1768E0",
        "accent_yellow": "#FFD700",
        "neutral_white": "#F5F7F8",
        "clean_white": "#FFFFFF",
        "dark_gray": "#2C3E50",
        "price_red": "#E63946",
        "success_green": "#10B981",
        "hover_gray": "#F3F4F6",
        "brand_black": "#1A1A1A",
        "border_gray": "#E0E0E0",
        "shadow_light": "#00000015",
    }
    
    mock_item = {
        "token": "CAR-999",
        "category": "Car",
        "title": "Nissan Serena 2.0 S-Hybrid Highway Star",
        "price": 120000,
        "location": "Penang",
        "year": "2019",
        "mileage": "86000",
        "description": "Careful owner, 100% accident free. Full service record at Nissan center. Direct owner deal. Price is negotiable for serious buyers. Smooth engine and gearbox.",
        "seller": "Shankar",
        "seller_type": "Verified Dealer",
        "phone": "+60 12-345 6789", 
        "posted": "1 week ago",
        "images": [
            "https://picsum.photos/800/600?random=1",
            "https://picsum.photos/800/600?random=2",
            "https://picsum.photos/800/600?random=3",
            "https://picsum.photos/800/600?random=4"
        ],
        "raw_data": {
            "salutation": "Mr.",
            "owner_name": "Shankar Auto",
            "color": "Pearl White",
            "gearbox": "CVT Auto",
            "mfg_year": "2019",
            "mileage": "86000",
            "phone": "+60 12-345 6789"
        }
    }
    
    def handle_back(btn):
        btn.content.value = "⬅ Navigating..."
        btn.update()
        print("Back button clicked!")

    def handle_chat(item, btn):
        pass 

    def handle_call(item, btn):
        pass 

    def handle_fav(item, btn):
        if "🤍" in btn.content.value:
            btn.content.value = "❤️ Saved"
        else:
            btn.content.value = "🤍 Save"
        btn.update()

    def handle_share(item, btn):
        pass 

    detail_view = get_professional_detail_view(
        item=mock_item,
        theme=theme,
        on_back=handle_back,
        on_chat=handle_chat,
        on_call=handle_call,
        on_fav=handle_fav,
        on_share=handle_share
    )
    
    page.add(detail_view)

if __name__ == "__main__":
    ft.app(target=main)