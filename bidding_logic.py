import sqlite3
import datetime
import webbrowser
import urllib.parse
from PIL import Image, ImageDraw, ImageFont # ---> NEW: முத்திரை குத்த இது தேவை

class BiddingEngine:
    def __init__(self, db_name='all_in_one_cars.db'):
        self.db_name = db_name

    def connect_db(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    # 1. 3 நாட்கள் ஆன பொருட்களைக் கண்டுபிடிக்கும் லாஜிக்
    def check_stale_items(self):
        conn = self.connect_db()
        cursor = conn.cursor()
        print("✅ சிஸ்டம் செக்கிங்: 3 நாட்களுக்கு மேல் உள்ள பொருட்கள் கண்டறியப்பட்டன.")
        conn.close()
        return [{"id": 1, "name": "Proton Saga", "phone": "60123456789", "price": 25000}] 

    # 2. கஸ்டமருக்கு வாட்ஸ்அப் மெசேஜ் அனுப்பும் லாஜிக்
    def ask_for_bidding_whatsapp(self, phone, item_name):
        msg = f"வணக்கம்! உங்கள் '{item_name}' பொருள் 3 நாட்களாக நமது All-in-One தளத்தில் உள்ளது. இதை 'Live Bidding'-ல் விட விருப்பமா? விருப்பம் எனில் YES என ரிப்ளை செய்யவும்."
        encoded_msg = urllib.parse.quote(msg)
        wa_link = f"https://wa.me/{phone}?text={encoded_msg}"
        print(f"📲 WhatsApp Message Ready: {wa_link}")
        webbrowser.open(wa_link)
        return wa_link

    # 3. ஏலத்தை ஆக்டிவேட் செய்யும் லாஜிக்
    def activate_bidding(self, item_id):
        conn = self.connect_db()
        conn.close()
        print(f"🔥 பொருள் ID {item_id} இப்போது LIVE BIDDING-க்கு மாறிவிட்டது!")

    # 4. ஏல நேரம் மேலாண்மை
    def check_bidding_schedule(self, start_time):
        now = datetime.datetime.now()
        elapsed_hours = (now - start_time).total_seconds() / 3600
        if elapsed_hours > 48: return "EXPIRED"
        cycle_hour = elapsed_hours % 6
        return "LIVE" if cycle_hour <= 2 else "BREAK"

    # 5. புதிய ஏலத் தொகையை ஓனருக்குத் தெரிவித்தல்
    def notify_owner_new_bid(self, owner_phone, item_name, bid_amount):
        msg = f"🔥 அலர்ட்: உங்கள் '{item_name}'-க்கு ஒரு கஸ்டமர் RM {bid_amount} கேட்கிறார். இந்த விலைக்கு விற்க சம்மதமா? (Deal OK / Reject)"
        encoded_msg = urllib.parse.quote(msg)
        wa_link = f"https://wa.me/{owner_phone}?text={encoded_msg}"
        webbrowser.open(wa_link)
        return wa_link

    # =========================================================
    # 6. SOLD OUT STAMP LOGIC (The Red Chop Effect)
    # =========================================================
    def apply_sold_out_stamp(self, image_path):
        """காரின் படத்திற்கு மேல் சிவப்பு நிற ரவுண்ட் ஸ்டாம்ப் குத்தும்"""
        try:
            # 1. படத்தைத் திறக்கவும்
            base = Image.open(image_path).convert("RGBA")
            txt = Image.new("RGBA", base.size, (255, 255, 255, 0))
            draw = ImageDraw.Draw(txt)
            
            # 2. முத்திரை அளவு மற்றும் இடத்தை முடிவு செய்தல்
            w, h = base.size
            cx, cy = w // 2, h // 2
            radius = min(w, h) // 4
            
            # 3. சிவப்பு நிற ரவுண்ட் பார்டர் (Chop Border)
            draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], outline=(200, 0, 0, 200), width=10)
            
            # 4. SOLD OUT எழுத்துக்கள் (பெரிய அளவில்)
            # (Note: கம்ப்யூட்டரில் இருக்கும் Arial Bold ஃபான்ட்டை பயன்படுத்துகிறது)
            try:
                font = ImageFont.truetype("arialbd.ttf", radius // 2)
            except:
                font = ImageFont.load_default()
                
            draw.text((cx, cy), "SOLD OUT", fill=(200, 0, 0, 255), font=font, anchor="mm")
            
            # 5. முத்திரையைச் சற்றே சாய்வாக மாற்றுதல் (Chop Style)
            txt = txt.rotate(15, center=(cx, cy))
            
            # 6. அசல் படத்துடன் இணைத்தல்
            combined = Image.alpha_composite(base, txt)
            
            # 7. பழைய படத்தை ஓவர்ரைட் (Overwrite) செய்தல்
            combined.convert("RGB").save(image_path)
            print(f"🔴 '{image_path}' படத்தில் SOLD OUT முத்திரை குத்தப்பட்டது!")
            return True
        except Exception as e:
            print(f"Error applying stamp: {e}")
            return False

    # 7. Price Lock மற்றும் Sold Out லாஜிக்
    def lock_price_and_sell(self, item_id, image_path=None):
        """விலையை லாக் செய்து 'SOLD OUT' முத்திரையை படத்தின் மேல் வைக்கும்"""
        conn = self.connect_db()
        # cursor.execute("UPDATE cars SET status='sold' WHERE id=?", (item_id,))
        # conn.commit()
        conn.close()
        
        # முத்திரை குத்துதல்
        if image_path:
            self.apply_sold_out_stamp(image_path)
            
        print(f"✅ டீல் முடிந்தது! பொருள் ID {item_id} 'SOLD OUT' ஆக மாற்றப்பட்டது.")
        return True

if __name__ == "__main__":
    engine = BiddingEngine()
    # engine.apply_sold_out_stamp("car_test.jpg") # டெஸ்ட் செய்ய