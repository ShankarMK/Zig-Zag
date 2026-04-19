import flet as ft

def get_daily_jobs_sidebar(brand_yellow, brand_black):
    jobs = [
        ("Grab Driver Wanted", "Penang Island", "RM 3,000/mo"),
        ("Shop Cashier", "Prangin Mall", "RM 1,500/mo"),
        ("Freelance Data Entry", "Remote", "RM 50/day"),
        ("Lorry Driver (3 Ton)", "Butterworth", "RM 2,500/mo"),
        ("Promoter Part-time", "Gurney Plaza", "RM 80/day"),
        ("Kitchen Helper", "George Town", "RM 1,200/mo"),
        ("Delivery Rider", "Bayan Lepas", "RM 100/day")
    ]
    
    job_controls = []
    for title, loc, pay in jobs:
        job_controls.append(
            ft.Container(
                content=ft.Column([
                    ft.Text(title, weight="bold", size=13, color=brand_black),
                    ft.Container(height=2),
                    ft.Row([
                        ft.Text(f"📍 {loc}", size=10, color="#666666"),
                        ft.Text(f"💰 {pay}", size=11, color="green", weight="bold")
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ], spacing=0),
                bgcolor="white",
                padding=10,
                border_radius=8,
                border=ft.border.all(1, "#EAEAEA"),
                ink=True
            )
        )

    return ft.Container(
        content=ft.Column([
            ft.Container(
                content=ft.Text("📌 LATEST DAILY JOBS", weight="bold", size=14, color=brand_black),
                bgcolor=brand_yellow,
                padding=10,
                border_radius=8,
                alignment=ft.Alignment(0, 0)
            ),
            ft.Column(job_controls, spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        ], spacing=10),
        width=300,
        expand=True,
        bgcolor="#FAFAFA",
        border_radius=12,
        padding=15,
        border=ft.border.all(1, "#DDDDDD"),
        shadow=ft.BoxShadow(blur_radius=5, color="#1A000000")
    )