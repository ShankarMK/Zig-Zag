import flet as ft

def main(page: ft.Page):
    dropdown_ref = ft.Ref[ft.Container]()

    # Mouse ulla ponalum (true), veliya vanthalum (false) work aagura function
    def autos_hover(e):
        if e.data == "true":
            dropdown_ref.current.opacity = 1
        else:
            dropdown_ref.current.opacity = 0
        page.update()

    # Touch screen-ku toggle aaga (itha appadiye vachirukken)
    def autos_click(e):
        if dropdown_ref.current.opacity == 0:
            dropdown_ref.current.opacity = 1
        else:
            dropdown_ref.current.opacity = 0
        page.update()

    autos_menu = ft.Container(
        content=ft.Text("Autos", size=20, weight="bold", color="black"),
        on_click=autos_click,  # Hover-ah inga irunthu eduthachu
        padding=5
    )

    dropdown_items = ft.Container(
        content=ft.Column(
            [
                ft.Text("Cars"),
                ft.Text("Certified Cars"),
                ft.Text("Number Plates"),
                ft.Text("Motorcycles"),
                ft.Text("Car Accessories & Parts"),
                ft.Text("Motorcycle Accessories & Parts"),
                ft.Text("Other Accessories & Parts"),
                ft.Text("Commercial Vehicle & Boats"),
            ],
            spacing=5,
        ),
        bgcolor="#f0f0f0",
        padding=10,
        opacity=0,               
        animate_opacity=300,     
        ref=dropdown_ref,
    )

    # Namma pesuna puthu logic: Rendaithyum orey Container-la pottu hover add panrathu
    menu_wrapper = ft.Container(
        content=ft.Column(
            [
                autos_menu,
                dropdown_items,
            ],
            spacing=0, # Rendu box-kum naduvula gap illama irukka
        ),
        on_hover=autos_hover # <-- Inga update panni irukken
    )

    page.add(menu_wrapper)

ft.app(target=main)