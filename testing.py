import customtkinter as ctk
from PIL import Image, ImageTk
from tkinter import filedialog

class AllInOneApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("All in One - Second Hand Market")
        self.geometry("900x1000")
        self.configure(fg_color="#F0F0F0") # லேசான சாம்பல் நிற பின்னணி

        # 1. Header Section (நம்ம டிசைன் படி பச்சை நிற ஹெடர்)
        self.header_frame = ctk.CTkFrame(self, fg_color="#FFA228", height=180, corner_radius=0)
        self.header_frame.pack(fill="x", side="top")
        
        # ஹெடர் டெக்ஸ்ட் - வெள்ளை நிறத்தில்
        self.header_label = ctk.CTkLabel(self.header_frame, 
                                         text="PRE-OWNED GADGET\nWEEKEND SALE", 
                                         font=("Arial Bold", 35), text_color="white", justify="left")
        self.header_label.place(relx=0.05, rely=0.2)

        self.sub_label = ctk.CTkLabel(self.header_frame, 
                                      text="Quality Tested. All in One.", 
                                      font=("Arial", 18), text_color="#FFD700") # மஞ்சள் நிற சப்-டைட்டில்
        self.sub_label.place(relx=0.05, rely=0.7)

        # 2. Main Body (6 பெட்டிகள் கொண்ட கிரிட்)
        self.body_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.body_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.cards = []
        # 6 பெட்டிகளை உருவாக்க லூப்
        for i in range(3):
            for j in range(2):
                self.create_product_card(i, j)

        self.body_frame.grid_columnconfigure((0, 1), weight=1)
        self.body_frame.grid_rowconfigure((0, 1, 2), weight=1)

    def create_product_card(self, row, col):
        # ஒவ்வொரு கார்டுக்கும் வெள்ளை பின்னணி மற்றும் பார்டர்
        card = ctk.CTkFrame(self.body_frame, fg_color="white", border_width=3, border_color="#CCCCCC", corner_radius=10)
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        
        # இடது பக்கம்: படம் வைக்கும் இடம் (Placeholder)
        img_label = ctk.CTkLabel(card, text="No Image", fg_color="#F9F9F9", width=220, height=180, corner_radius=5)
        img_label.place(relx=0.05, rely=0.1)

        # வலது பக்கம்: தள்ளுபடி லேபிள் (மஞ்சள் நிறம் - நம்ம டிசைன் போல)
        discount_tag = ctk.CTkLabel(card, text="SAVE UP TO\n30% OFF", 
                                     fg_color="#FFD700", text_color="black", 
                                     font=("Arial Bold", 12), width=100, height=180)
        discount_tag.place(relx=0.65, rely=0.0)

        # கீழே: SUPER PRICE லேபிள் (பச்சை நிறம்)
        price_tag = ctk.CTkLabel(card, text="SUPER PRICE", 
                                  fg_color="#02D102", text_color="white", 
                                  font=("Arial Bold", 12), width=100,height=100)
        price_tag.place(relx=0.65, rely=0.45)

        # பொருளின் பெயர் (கீழே)
        name_label = ctk.CTkLabel(card, text="Product Name Here", font=("Arial Bold", 14), text_color="black")
        name_label.place(relx=0.05, rely=0.75)

        # படம் அப்லோட் செய்ய பட்டன்
        upload_btn = ctk.CTkButton(card, text="Upload Photo", width=100, height=25, 
                                   fg_color="#006400", hover_color="#004d00",
                                   command=lambda: self.upload_image(img_label))
        upload_btn.place(relx=0.05, rely=0.88)

    def upload_image(self, label):
        file_path = filedialog.askopenfilename()
        if file_path:
            # படத்தை லோடு செய்து ரீசைஸ் செய்தல்
            img = Image.open(file_path)
            img = img.resize((150, 120))
            photo = ImageTk.PhotoImage(img)
            label.configure(image=photo, text="")
            label.image = photo # மெமரியில் வைக்க

if __name__ == "__main__":
    app = AllInOneApp()
    app.mainloop()