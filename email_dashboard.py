import flet as ft
import threading 
import time
from email_manager import EmailManager 

class EmailDashboard(ft.Container):
    def __init__(self):
        super().__init__()
        self.expand = True
        self.alignment = ft.alignment.Alignment(-1.0, -1.0)
        
        self.brand_blue = "#1768E0"
        self.brand_yellow = "#FFD700"
        self.folder_title = ft.Text("Inbox", size=22, weight="bold", color="#002D62")
        self.email_mgr = EmailManager()
        
        # தனித்தனி மெமரி (Memory Separation)
        self.inbox_emails = [] 
        self.sent_emails = []
        self.deleted_emails = [] 
        self.is_ascending = True 

        self.unread_text = ft.Text("Loading...", color="white", weight="bold", size=12)
        unread_badge = ft.Container(content=self.unread_text, bgcolor="red", padding=ft.padding.symmetric(horizontal=10, vertical=5), border_radius=12)

        search_field = ft.Container(
            content=ft.Row([ft.Text("🔍", size=16), ft.TextField(hint_text="Search emails...", border="none", height=40, expand=True)]),
            bgcolor="white", border_radius=8, padding=ft.padding.symmetric(horizontal=10), border=ft.border.all(1, "#E0E0E0"), width=250
        )

        self.compose_btn = ft.ElevatedButton(
            content=ft.Row([ft.Text("📝", size=16), ft.Text("Compose", color="#002D62", weight="bold")]),
            bgcolor=self.brand_yellow, height=40, on_click=lambda e: self.show_compose_modal()
        )

        top_bar = ft.Row([
            self.folder_title, ft.Container(width=10), unread_badge, ft.Container(expand=True), search_field, self.compose_btn,
            ft.Container(
                content=ft.Row([ft.Text("🔄", size=16), ft.Text("Refresh", color="#333333", weight="bold")]),
                border=ft.border.all(1, "#CCCCCC"), border_radius=8, padding=ft.padding.symmetric(horizontal=10),
                height=40, ink=True, bgcolor="white", on_click=lambda e: self.start_background_fetch(force_refresh=True)
            )
        ], alignment=ft.MainAxisAlignment.START)

        self.email_table = ft.DataTable(
            columns=[
                ft.DataColumn(label=ft.Row([ft.Text("Sender", weight="bold"), ft.Text("▼", size=10)]), on_sort=lambda e: self.sort_data()),
                ft.DataColumn(label=ft.Text("Subject", weight="bold")),
                ft.DataColumn(label=ft.Text("Date", weight="bold")),
                ft.DataColumn(label=ft.Text("Status", weight="bold")),
            ],
            rows=[], width=float("inf"), heading_row_color="#F0F4F8", border=ft.border.all(1, "#E0E0E0"), border_radius=8
        )
        
        self.delete_forever_container = ft.Container(
            content=ft.ElevatedButton(content=ft.Row([ft.Text("🗑️"), ft.Text("Delete Forever")]), bgcolor="red", color="white", on_click=self.confirm_delete_forever),
            visible=False, margin=ft.margin.only(top=10)
        )

        self.content = ft.Column([
            top_bar, ft.Container(height=20), 
            ft.Container(content=ft.Column([self.email_table, self.delete_forever_container]), bgcolor="white", padding=20, border_radius=12, shadow=ft.BoxShadow(blur_radius=15, color="#E8E8E8", spread_radius=2))
        ], scroll=ft.ScrollMode.AUTO)

    def safe_update(self):
        try:
            if self.page:
                self.update()
        except Exception:
            pass

    def did_mount(self):
        self.start_background_fetch()
        threading.Thread(target=self.auto_sync_worker, daemon=True).start()

    def auto_sync_worker(self):
        while True:
            time.sleep(60) 
            if self.folder_title.value == "Inbox":
                self.silent_sync()

    def silent_sync(self):
        try:
            fetched = self.email_mgr.fetch_inbox_emails(limit=7)
            existing_ids = [m.get("id") for m in self.inbox_emails]
            new_mails = [m for m in fetched if m.get("id") not in existing_ids]
            if new_mails:
                self.inbox_emails = new_mails + self.inbox_emails
                if self.folder_title.value == "Inbox":
                    self.render_emails(self.inbox_emails, is_loading=False)
        except: pass

    def sort_data(self):
        self.is_ascending = not self.is_ascending
        current_list = self.inbox_emails
        if self.folder_title.value == "Sent": current_list = self.sent_emails
        elif self.folder_title.value == "Deleted": current_list = self.deleted_emails
        current_list.reverse()
        self.render_emails(current_list, is_loading=False)

    def update_folder_title(self, new_title):
        self.folder_title.value = new_title
        self.compose_btn.visible = new_title not in ["Sent", "Deleted", "Important"]
        self.delete_forever_container.visible = (new_title == "Deleted")
        
        self.email_table.rows.clear()
        
        if new_title == "Inbox":
            if not self.inbox_emails: self.start_background_fetch()
            else: self.render_emails(self.inbox_emails, is_loading=False)
        elif new_title == "Sent":
            self.unread_text.value = "Loading..."
            self.safe_update()
            if not self.sent_emails: threading.Thread(target=self.fetch_sent_data, daemon=True).start()
            else: self.render_emails(self.sent_emails, is_loading=False)
        elif new_title == "Deleted":
            self.render_emails(self.deleted_emails, is_loading=False)
        else:
            self.email_table.rows.append(ft.DataRow(cells=[ft.DataCell(ft.Text(f"Folder '{new_title}' is empty.")), ft.DataCell(ft.Text("")), ft.DataCell(ft.Text("")), ft.DataCell(ft.Text(""))]))
            self.unread_text.value = "0 Items"
        self.safe_update()

    def fetch_sent_data(self):
        sent_data = self.email_mgr.fetch_sent_emails(limit=7)
        self.sent_emails = sent_data
        if self.folder_title.value == "Sent":
            self.render_emails(self.sent_emails, is_loading=False)

    def start_background_fetch(self, force_refresh=False):
        if self.folder_title.value == "Inbox":
            if force_refresh: self.inbox_emails = []
            threading.Thread(target=self.refresh_emails, daemon=True).start()
        elif self.folder_title.value == "Sent":
            if force_refresh: self.sent_emails = []
            threading.Thread(target=self.fetch_sent_data, daemon=True).start()

    def refresh_emails(self):
        if not self.inbox_emails:
            self.email_table.rows.clear()
            self.email_table.rows.append(ft.DataRow(cells=[ft.DataCell(ft.Text("Fetching Inbox... ⏳")), ft.DataCell(ft.Text("")), ft.DataCell(ft.Text("")), ft.DataCell(ft.Text(""))]))
            self.safe_update()
        
        self.inbox_emails = self.email_mgr.fetch_inbox_emails(limit=7)
        if self.folder_title.value == "Inbox":
            self.render_emails(self.inbox_emails, is_loading=False)

    def render_emails(self, emails_list, is_loading):
        self.email_table.rows.clear()
        if not emails_list:
            msg = "Trash is empty." if self.folder_title.value == "Deleted" else "No emails found."
            self.email_table.rows.append(ft.DataRow(cells=[ft.DataCell(ft.Text(msg, color="grey")), ft.DataCell(ft.Text("")), ft.DataCell(ft.Text("")), ft.DataCell(ft.Text(""))]))
            self.unread_text.value = "0 Items"
        else:
            unread_count = sum(1 for m in emails_list if m.get("is_unread", False))
            self.unread_text.value = "Refreshing..." if is_loading else f"{unread_count} Unread" if self.folder_title.value == "Inbox" else f"{len(emails_list)} Mails"
            
            for mail in emails_list:
                is_un = mail.get("is_unread", False)
                st_txt = "Unread" if is_un else "Read"
                st_col = "#4CAF50" if is_un else "#9E9E9E"
                if self.folder_title.value == "Deleted": st_txt, st_col = "Deleted", "red"
                
                self.email_table.rows.append(ft.DataRow(cells=[
                    ft.DataCell(ft.Text(str(mail["sender"])[:20], weight="bold" if is_un else "normal"), on_tap=lambda e, m=mail: self.show_read_modal(m)),
                    ft.DataCell(ft.Text(str(mail["subject"])[:30])),
                    ft.DataCell(ft.Text(str(mail["date"])[:16])),
                    ft.DataCell(ft.Container(content=ft.Text(st_txt, color="white", size=11), bgcolor=st_col, padding=5, border_radius=4)),
                ]))
        self.safe_update()

    def show_read_modal(self, mail):
        if self.folder_title.value == "Inbox":
            mail["is_unread"] = False
            threading.Thread(target=self.email_mgr.mark_as_read, args=(mail.get("id", ""),), daemon=True).start()
            self.render_emails(self.inbox_emails, False)

        def on_soft_delete(e):
            self.close_modal(dlg)
            # 🌟 MASTER FIX: Remove from active memories
            if mail in self.inbox_emails: self.inbox_emails.remove(mail)
            if mail in self.sent_emails: self.sent_emails.remove(mail)
            
            self.deleted_emails.insert(0, mail) 
            threading.Thread(target=self.email_mgr.soft_delete_email, args=(mail.get("id", ""),), daemon=True).start()
            
            current_list = self.inbox_emails if self.folder_title.value == "Inbox" else self.sent_emails
            self.render_emails(current_list, False)
            if self.page:
                self.page.snack_bar = ft.SnackBar(ft.Text("Moved to Deleted Folder", color="white"), bgcolor="#002D62")
                self.page.snack_bar.open = True
                self.page.update()

        delete_btn = ft.Container(content=ft.Text("🗑️ Delete", color="red", weight="bold"), ink=True, padding=10, border_radius=5, border=ft.border.all(1, "red"), on_click=on_soft_delete) if self.folder_title.value != "Deleted" else ft.Container()

        dlg = ft.AlertDialog(
            content_padding=0, shape=ft.RoundedRectangleBorder(radius=10),
            content=ft.Container(
                width=800, height=500, bgcolor="white", border_radius=10, 
                content=ft.Column([
                    ft.Container(
                        content=ft.Row([
                            ft.Row([ft.Text("✉️", size=18), ft.Text(mail["subject"], size=18, weight="bold", color="white")]), 
                            ft.Container(content=ft.Text("✖", color="white", size=16, weight="bold"), ink=True, padding=5, on_click=lambda e: self.close_modal(dlg))
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), 
                        bgcolor=self.brand_blue, padding=15, border_radius=ft.border_radius.only(top_left=10, top_right=10)
                    ),
                    ft.Container(
                        padding=20, expand=True, content=ft.Column([
                            ft.Row([
                                ft.CircleAvatar(content=ft.Text(str(mail["sender"])[0].upper()), bgcolor="#EEEEEE", color="black"), 
                                ft.Column([ft.Text(mail["sender"], weight="bold"), ft.Text(mail["date"], size=12, color="grey")], spacing=2),
                                ft.Container(expand=True),
                                delete_btn 
                            ]),
                            ft.Divider(color="#E0E0E0", height=20),
                            ft.Text("This is the email message body. It will be loaded from the Gmail API soon.\n\nBest Regards,\nUser", size=15),
                            ft.Container(height=40),
                            ft.ElevatedButton(
                                content=ft.Row([ft.Text("↩️", size=16), ft.Text("Reply", weight="bold", color="#002D62")]), 
                                bgcolor=self.brand_yellow, 
                                on_click=lambda e: self.show_compose_modal(prefill_to=mail["sender"], prefill_subject=f"Re: {mail['subject']}")
                            )
                        ], scroll=ft.ScrollMode.AUTO)
                    )
                ]) 
            )
        )
        self.page.overlay.append(dlg)
        dlg.open = True
        self.page.update()

    def confirm_delete_forever(self, e):
        dlg = ft.AlertDialog(title=ft.Text("Delete Forever?", weight="bold", color="red"), actions=[
            ft.TextButton("Cancel", on_click=lambda e: self.close_modal(dlg)),
            ft.ElevatedButton("Yes, Delete", bgcolor="red", color="white", on_click=lambda e: self.execute_delete_forever(dlg))
        ])
        self.page.overlay.append(dlg)
        dlg.open = True
        self.page.update()

    def execute_delete_forever(self, dlg):
        self.close_modal(dlg)
        self.deleted_emails.clear() 
        threading.Thread(target=self.email_mgr.delete_forever, daemon=True).start()
        self.render_emails([], False)
        if self.page:
            self.page.snack_bar = ft.SnackBar(ft.Text("Emails permanently deleted!", color="white"), bgcolor="green")
            self.page.snack_bar.open = True
            self.page.update()

    # =====================================================================
    # 🌟 ENTERPRISE LEVEL: PREMIUM COMPOSE MODAL (CONNECTED)
    # =====================================================================
    def show_compose_modal(self, prefill_to="", prefill_subject=""):
        chips_row = ft.Row(wrap=True, spacing=5)
        
        def add_chip(e=None):
            val = to_input.value.strip()
            if val:
                chip = ft.Container(
                    content=ft.Row([ft.Text(val, size=12, color="#002D62"), ft.Text("✖", size=10, color="grey")], spacing=5), 
                    bgcolor="#E6F0FF", padding=ft.padding.symmetric(horizontal=10, vertical=4), border_radius=15, border=ft.border.all(1, "#B3D4FF"), 
                    ink=True, on_click=lambda e, c=val: remove_chip(e.control)
                )
                chips_row.controls.append(chip)
                to_input.value = ""
                chips_row.update()
                to_input.update()
                
        def remove_chip(control):
            chips_row.controls.remove(control)
            chips_row.update()

        if prefill_to:
            chip = ft.Container(
                content=ft.Row([ft.Text(prefill_to, size=12, color="#002D62"), ft.Text("✖", size=10, color="grey")], spacing=5), 
                bgcolor="#E6F0FF", padding=ft.padding.symmetric(horizontal=10, vertical=4), border_radius=15, border=ft.border.all(1, "#B3D4FF"), 
                ink=True, on_click=lambda e: remove_chip(e.control)
            )
            chips_row.controls.append(chip)

        to_input = ft.TextField(border=ft.InputBorder.NONE, hint_text="Add recipient (press Enter)..." if not prefill_to else "", height=30, content_padding=5, width=300, on_submit=add_chip)

        cc_bcc_fields = ft.Column([
            ft.Row([ft.Text("Cc:", width=50, color="grey"), ft.TextField(border="none", expand=True, height=30, content_padding=5)]), 
            ft.Divider(height=1, color="#E0E0E0"),
            ft.Row([ft.Text("Bcc:", width=50, color="grey"), ft.TextField(border="none", expand=True, height=30, content_padding=5)])
        ], visible=False, spacing=0)

        def toggle_cc(e):
            cc_bcc_fields.visible = not cc_bcc_fields.visible
            e.control.text = "Cc / Bcc ▲" if cc_bcc_fields.visible else "Cc / Bcc ▼"
            e.control.update()
            cc_bcc_fields.update()

        # 🌟 LOGIC: Notification for inactive buttons
        def show_feat_notify(e, name):
            if self.page:
                self.page.snack_bar = ft.SnackBar(ft.Text(f"'{name}' feature is wired up & coming soon!", color="white"), bgcolor=self.brand_blue)
                self.page.snack_bar.open = True
                self.page.update()

        subject_input = ft.TextField(value=prefill_subject, border=ft.border.all(1, "#E0E0E0"), border_radius=6, height=40, content_padding=10, expand=True)
        body_input = ft.TextField(value="\n\n\nBest Regards,\nZig-Zag Team", multiline=True, min_lines=8, border="none", content_padding=15)

        toolbar = ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Text(" 𝗕 ", weight="bold", size=16, color="grey"), on_click=lambda e: show_feat_notify(e, "Bold"), ink=True), 
                ft.Container(content=ft.Text(" 𝐼 ", italic=True, size=16, color="grey"), on_click=lambda e: show_feat_notify(e, "Italic"), ink=True), 
                ft.Container(content=ft.Text(" 𝗨 ", size=16, color="grey"), on_click=lambda e: show_feat_notify(e, "Underline"), ink=True), 
                ft.Container(content=ft.Text(" 📋 ", size=14, color="grey"), on_click=lambda e: show_feat_notify(e, "Clipboard"), ink=True), 
                ft.Container(content=ft.Text("📎", size=16, color="grey"), on_click=lambda e: show_feat_notify(e, "Attachment"), ink=True) 
            ], spacing=10), 
            bgcolor="#F5F7F8", padding=ft.padding.symmetric(horizontal=10, vertical=6), border=ft.border.only(bottom=ft.BorderSide(1, "#E0E0E0"))
        )

        def execute_send(e):
            add_chip() 
            recipients = [chip.content.controls[0].value for chip in chips_row.controls]
            to_address = ", ".join(recipients)
            subj = subject_input.value
            bod = body_input.value

            if not to_address:
                if self.page:
                    self.page.snack_bar = ft.SnackBar(ft.Text("Please add a recipient!", color="white"), bgcolor="red")
                    self.page.snack_bar.open = True
                    self.page.update()
                return

            self.close_modal(dlg)
            
            def bg_send():
                success = self.email_mgr.send_email(to_address, subj, bod)
                if self.page:
                    if success:
                        new_sent = {
                            "id": "temp_" + str(int(time.time())), 
                            "sender": f"To: {to_address}", 
                            "subject": subj, 
                            "date": "Just now", 
                            "is_unread": False
                        }
                        self.sent_emails.insert(0, new_sent)
                        if self.folder_title.value == "Sent":
                            self.render_emails(self.sent_emails, False)
                        self.page.snack_bar = ft.SnackBar(ft.Text("🚀 Email Sent & Saved!", color="white"), bgcolor="green")
                    else:
                        self.page.snack_bar = ft.SnackBar(ft.Text("❌ Failed to send email.", color="white"), bgcolor="red")
                    self.page.snack_bar.open = True
                    self.page.update()

            threading.Thread(target=bg_send, daemon=True).start()

        dlg = ft.AlertDialog(
            content_padding=0, shape=ft.RoundedRectangleBorder(radius=10),
            content=ft.Container(
                width=800, height=600, bgcolor="white", border_radius=10, 
                content=ft.Column([
                    ft.Container(
                        content=ft.Row([
                            ft.Row([ft.Text("✉️", size=18), ft.Text("Compose Email", size=16, weight="bold", color="white")]), 
                            ft.Container(content=ft.Text("✖", color="white", size=16, weight="bold"), ink=True, padding=5, on_click=lambda e: self.close_modal(dlg))
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), 
                        bgcolor=self.brand_blue, padding=12, border_radius=ft.border_radius.only(top_left=10, top_right=10)
                    ),
                    ft.Container(
                        padding=20, expand=True, content=ft.Column([
                            ft.Row([ft.Text("To:", weight="bold", width=60), ft.Container(content=ft.Row([chips_row, to_input], wrap=True), expand=True, border=ft.border.all(1, "#E0E0E0"), border_radius=6, padding=5)]),
                            ft.Row([ft.TextButton("Cc / Bcc ▼", on_click=toggle_cc)]),
                            cc_bcc_fields,
                            
                            ft.Row([ft.Text("Subject:", weight="bold", width=60), subject_input]),
                            ft.Container(height=10),
                            ft.Container(border=ft.border.all(1, "#E0E0E0"), border_radius=6, content=ft.Column([toolbar, body_input], spacing=0)),
                            ft.Container(height=10),
                            
                            ft.Container(content=ft.Row([ft.Text("📎", size=16, color="grey"), ft.Text("Drag and Drop files here or click to attach", color="grey")], alignment=ft.MainAxisAlignment.CENTER), border=ft.border.all(1, "#CCCCCC"), border_radius=6, padding=15, ink=True, bgcolor="#FAFAFA", on_click=lambda e: show_feat_notify(e, "Attachment")),
                            ft.Container(height=15),
                            
                            ft.Row([
                                ft.ElevatedButton(content=ft.Text("Send 🚀", weight="bold", color="#2C3E50"), bgcolor=self.brand_yellow, on_click=execute_send),
                                ft.Container(content=ft.Text("📅", size=18), tooltip="Schedule Send", ink=True, padding=8, on_click=lambda e: show_feat_notify(e, "Schedule")), 
                                ft.OutlinedButton("Save Draft", on_click=lambda e: show_feat_notify(e, "Save Draft")),
                                ft.TextButton("Discard", on_click=lambda e: self.close_modal(dlg))
                            ], alignment=ft.MainAxisAlignment.START)
                            
                        ], spacing=10, scroll=ft.ScrollMode.AUTO) 
                    )
                ]) 
            )
        )
        self.page.overlay.append(dlg)
        dlg.open = True
        self.page.update()

    def close_modal(self, dlg):
        dlg.open = False
        self.page.update()