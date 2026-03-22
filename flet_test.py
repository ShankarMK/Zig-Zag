# app.py
import flet as ft

def main(page: ft.Page):
    page.title = "ONLINE MARKETPLACE"
    page.window_width = 1100
    page.window_height = 120
    page.bgcolor = "#000000"
    page.padding = 16

    # Search prefix using emoji to avoid Icon API differences
    search_prefix = ft.Container(
        content=ft.Text("🔍", size=18, color="white"),
        padding=ft.Padding(10, 6, 10, 6),
        bgcolor="#111111",
        border_radius=12,
    )

    search_input = ft.TextField(
        hint_text="Search...",
        expand=True,
        bgcolor="#111111",
        color="white",
        border_radius=12,
        content_padding=ft.Padding(12, 8, 12, 8),
    )

    search_box = ft.Row(
        controls=[search_prefix, ft.Container(width=8), search_input],
        spacing=0,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    category_dropdown = ft.Dropdown(
        hint_text="Categories",
        options=[
            ft.dropdown.Option("Home & Personal"),
            ft.dropdown.Option("Vehicles"),
            ft.dropdown.Option("Properties"),
            ft.dropdown.Option("Electronics"),
            ft.dropdown.Option("Leisure/Sports/Hobbies"),
            ft.dropdown.Option("Business To Business"),
            ft.dropdown.Option("Pets"),
            ft.dropdown.Option("Jobs & Services"),
        ],
        width=260,
        bgcolor="#111111",
        color="white",
        border_radius=12,
    )

    sell_button = ft.Container(
        content=ft.Text("SELL", size=14, weight=ft.FontWeight.BOLD, color="white"),
        padding=ft.Padding(18, 10, 18, 10),
        bgcolor="#FF4500",
        border_radius=12,
        shadow=ft.BoxShadow(blur_radius=18, color="#FF6A33"),
    )

    find_button = ft.Container(
        content=ft.Text("FIND", size=14, weight=ft.FontWeight.BOLD, color="white"),
        padding=ft.Padding(18, 10, 18, 10),
        bgcolor="#00BFFF",
        border_radius=12,
        shadow=ft.BoxShadow(blur_radius=18, color="#33D1FF"),
    )

    actions = ft.Row(
        controls=[
            ft.Container(content=ft.Text("🔔", color="white"), padding=8),
            ft.Container(content=ft.Text("👤", color="white"), padding=8),
        ],
        spacing=6,
    )

    left_group = ft.Row(controls=[search_box, ft.Container(width=12), category_dropdown], spacing=12)
    right_group = ft.Row(controls=[sell_button, ft.Container(width=8), find_button, ft.Container(width=12), actions], spacing=8)

    header = ft.Row(
        controls=[left_group, right_group],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        expand=True,
    )

    page.add(ft.Container(content=header, padding=ft.Padding(8, 8, 8, 8)))

if __name__ == "__main__":
    ft.app(target=main)