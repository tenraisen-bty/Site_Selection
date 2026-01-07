import customtkinter as ctk
from tkinter import filedialog
import pandas as pd
import os
import subprocess 
import csv

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class SiteSelectionApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Dynamic Site Selection Tool")
        self.geometry("900x700")
        
        self.dosya_yolu = None
        self.sutun_ayarlari = {} 

        # --- BAŞLIK ---
        self.lbl_title = ctk.CTkLabel(self, text="Site Selection & Optimization", font=("Arial", 20, "bold"))
        self.lbl_title.pack(pady=10)

        # --- DOSYA YÜKLEME ---
        self.frame_top = ctk.CTkFrame(self)
        self.frame_top.pack(pady=10, padx=20, fill="x")

        self.btn_dosya_sec = ctk.CTkButton(self.frame_top, text="Select Excel File", command=self.dosya_sec_fonksiyonu, height=40)
        self.btn_dosya_sec.pack(side="left", padx=10, pady=10)

        self.label_dosya = ctk.CTkLabel(self.frame_top, text="No file selected")
        self.label_dosya.pack(side="left", padx=10)

        # --- LİSTE VE AYARLAR ---
        self.frame_list = ctk.CTkFrame(self)
        self.frame_list.pack(pady=10, padx=20, fill="both", expand=True)

        ctk.CTkLabel(self.frame_list, text="COLUMN SETTINGS", font=("Arial", 14, "bold")).pack(pady=5)
        ctk.CTkLabel(self.frame_list, text="Define Preference (Min/Max) and Weight (0-1) for each factor.", text_color="gray").pack(pady=2)

        self.switch_var = ctk.StringVar(value="off")
        self.switch_agirlik = ctk.CTkSwitch(self.frame_list, text="Manual Weights Mode", 
                                            command=self.agirlik_modu_degistir,
                                            variable=self.switch_var, onvalue="on", offvalue="off")
        self.switch_agirlik.pack(pady=5)

        # Scroll Alanı
        self.scroll_frame = ctk.CTkScrollableFrame(self.frame_list, label_text="Factors")
        self.scroll_frame.pack(pady=10, padx=10, fill="both", expand=True)

        # --- ALT KISIM (HESAPLA) ---
        self.frame_bottom = ctk.CTkFrame(self)
        self.frame_bottom.pack(pady=10, padx=20, fill="x")

        self.btn_hesapla = ctk.CTkButton(self.frame_bottom, text="RUN ANALYSIS (R)", command=self.verileri_al, state="disabled", fg_color="green", height=50, font=("Arial", 14, "bold"))
        self.btn_hesapla.pack(pady=10, fill="x")
        
        self.label_sonuc = ctk.CTkLabel(self.frame_bottom, text="", font=("Arial", 14))
        self.label_sonuc.pack(pady=5)

    def dosya_sec_fonksiyonu(self):
        dosya = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls")])
        if dosya:
            self.dosya_yolu = dosya
            self.label_dosya.configure(text=os.path.basename(dosya))
            self.arayuzu_olustur()
            self.btn_hesapla.configure(state="normal")
            self.label_sonuc.configure(text="")

    def arayuzu_olustur(self):
        # Listeyi temizle
        for widget in self.scroll_frame.winfo_children(): widget.destroy()
        self.sutun_ayarlari = {} 

        try:
            df = pd.read_excel(self.dosya_yolu)
        except Exception as e:
            self.label_sonuc.configure(text=f"Error reading file: {e}", text_color="red")
            return

        # Başlıklar
        ctk.CTkLabel(self.scroll_frame, text="Factor Name", font=("Arial", 11, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.scroll_frame, text="Preference", font=("Arial", 11, "bold")).grid(row=0, column=1, padx=10, pady=5)
        ctk.CTkLabel(self.scroll_frame, text="Weight", font=("Arial", 11, "bold")).grid(row=0, column=2, padx=10, pady=5)

        row_idx = 1
        for col in df.columns:
            # Şehir sütunlarını atla
            if any(x in col.lower() for x in ["cities", "city", "sehir", "il_adi", "il"]):
                continue
            
            # Sadece sayısal sütunlar
            if not pd.api.types.is_numeric_dtype(df[col]):
                continue

            # 1. İsim
            lbl = ctk.CTkLabel(self.scroll_frame, text=col)
            lbl.grid(row=row_idx, column=0, padx=10, pady=5, sticky="w")

            # 2. Min/Max
            seg_btn = ctk.CTkSegmentedButton(self.scroll_frame, values=["Min", "Max"])
            seg_btn.set("Max") # Varsayılan: Büyük İyidir
            
            # İpucu: Maliyet, Mesafe gibi kelimeler geçiyorsa otomatik Min yap
            if any(x in col.lower() for x in ["cost", "maliyet", "distance", "uzaklik", "price"]):
                seg_btn.set("Min")
            
            seg_btn.grid(row=row_idx, column=1, padx=10, pady=5)

            # 3. Ağırlık Girişi
            entry_weight = ctk.CTkEntry(self.scroll_frame, placeholder_text="Auto", width=80)
            entry_weight.grid(row=row_idx, column=2, padx=10, pady=5)
            entry_weight.configure(state="disabled", fg_color="gray25")

            self.sutun_ayarlari[col] = {"preference": seg_btn, "weight": entry_weight}
            row_idx += 1

    def agirlik_modu_degistir(self):
        durum = "normal" if self.switch_var.get() == "on" else "disabled"
        renk = "gray10" if self.switch_var.get() == "on" else "gray25"
        for _, widgets in self.sutun_ayarlari.items():
            widgets["weight"].configure(state=durum, fg_color=renk)

    def verileri_al(self):
        self.label_sonuc.configure(text="Calculating...", text_color="yellow")
        self.update()

        # 1. Kullanıcı Verilerini Topla (CSV Hazırla)
        final_rows = []
        total_weight = 0
        auto_count = 0
        temp_data = []
        
        for col, widgets in self.sutun_ayarlari.items():
            pref = widgets["preference"].get()
            val = None
            if self.switch_var.get() == "on":
                try: 
                    w_str = widgets["weight"].get().replace(",", ".")
                    val = float(w_str)
                    total_weight += val
                except: pass
            
            if val is None: auto_count += 1
            temp_data.append({"col": col, "pref": pref, "val": val})

        # Otomatik dağıtım
        remaining = max(0, 1.0 - total_weight)
        auto_val = remaining / auto_count if auto_count > 0 else 0

        for item in temp_data:
            final_w = item["val"] if item["val"] is not None else auto_val
            final_rows.append([item["col"], item["pref"], final_w])

        # CSV Yaz
        param_file = "temp_params.csv"
        try:
            with open(param_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["col_name", "preference", "weight"])
                writer.writerows(final_rows)
        except Exception as e:
            self.label_sonuc.configure(text=f"CSV Error: {e}", text_color="red")
            return

        # --- DEĞİŞİKLİK BURADA: Masaüstü Yolu Bulma ---
        
        # Kullanıcının masaüstü yolunu otomatik bul
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        
        # R scriptine klasör adı olarak Masaüstü yolunu veriyoruz
        klasor_adi = desktop_path
        
        # ---------------------------------------------

        # --- R PATH (KENDİ BİLGİSAYARINA GÖRE KONTROL ET) ---
        r_yolu = r"C:\Program Files\R\R-4.5.2\bin\Rscript.exe" 
        
        script_dizini = os.path.dirname(os.path.abspath(__file__))
        r_dosyasi = os.path.join(script_dizini, "calculation.R")
        
        if not os.path.exists(r_yolu):
            self.label_sonuc.configure(text=f"R path incorrect!\nChecked: {r_yolu}", text_color="red"); return
        
        # Argümanlar: [R, Script, UserFile, ParamsCSV, OutputFolder]
        komut = [r_yolu, r_dosyasi, self.dosya_yolu, param_file, klasor_adi]
        
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            # cwd parametresi city.R'ın bulunması için kritik
            res = subprocess.run(komut, capture_output=True, text=True, check=True, startupinfo=startupinfo, cwd=script_dizini)
            
            print(res.stdout)
            self.label_sonuc.configure(text=f"Success! Saved to Desktop.", text_color="green")
        except subprocess.CalledProcessError as e:
            print(e.stderr)
            self.label_sonuc.configure(text="R Error. Check console.", text_color="red")

if __name__ == "__main__":
    app = SiteSelectionApp()
    app.mainloop()