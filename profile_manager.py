import flet as ft

def get_name_card_box(brand_blue, brand_yellow):
    return ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Text("✔", color=brand_yellow, size=16, weight="bold"),
                ft.Text("PREMIUM DEALER", size=10, weight="bold", color=brand_yellow)
            ], spacing=5),
            ft.Container(height=5),
            ft.Text("Santhirasegar", size=20, weight="bold", color="white"),
            ft.Text("ZIG-ZAG Official Partner", size=12, color="#E0E0E0"),
            ft.Container(height=15),
            ft.Row([ft.Text("📞", size=12), ft.Text("+60 1X-XXX XXXX", size=13, weight="bold", color="white")], spacing=8),
            ft.Row([ft.Text("📍", size=12), ft.Text("Penang, Malaysia", size=13, weight="bold", color="white")], spacing=8),
        ], spacing=2),
        width=300,
        height=160,
        bgcolor=brand_blue,
        border_radius=12,
        padding=20,
        shadow=ft.BoxShadow(blur_radius=10, color="#1A000000")
    )