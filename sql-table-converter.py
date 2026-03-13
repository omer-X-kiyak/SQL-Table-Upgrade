import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from tkinter import ttk
import re
import os
import threading

class SQLMergerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SQL Ultimate Merger v1.0 - Sadece Yapı ve Sadece Veri")
        self.root.geometry("800x650")
        self.root.configure(bg="#f0f0f0")

        self.yapi_yolu = tk.StringVar()
        self.veri_yolu = tk.StringVar()
        self.islem_devam_ediyor = False

        self.arayuz_olustur()

    def arayuz_olustur(self):
        style = ttk.Style()
        style.configure("TButton", font=("Segoe UI", 10))
        style.configure("TLabel", font=("Segoe UI", 10), background="#f0f0f0")

        main_frame = tk.Frame(self.root, bg="#f0f0f0", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(main_frame, text="SQL Tablo Güncelleme Aracı", font=("Segoe UI", 16, "bold"), bg="#f0f0f0", fg="#333").pack(pady=(0, 20))

        # 1. Dosya Seçimi (Yeni Yapı)
        tk.Label(main_frame, text="Yeni Tablo Yapılarını İçeren SQL Dosyası (Veriler Silinecek):").pack(anchor="w")
        yapi_frame = tk.Frame(main_frame, bg="#f0f0f0")
        yapi_frame.pack(fill="x", pady=(5, 15))
        tk.Entry(yapi_frame, textvariable=self.yapi_yolu, width=50).pack(side="left", padx=(0, 10), fill="x", expand=True)
        ttk.Button(yapi_frame, text="Dosya Seç", command=self.yapi_sec).pack(side="right")

        # 2. Dosya Seçimi (Eski Güncel Veri)
        tk.Label(main_frame, text="Güncel Verileri İçeren Eski SQL Dosyası (Sadece Veriler Alınacak):").pack(anchor="w")
        veri_frame = tk.Frame(main_frame, bg="#f0f0f0")
        veri_frame.pack(fill="x", pady=(5, 15))
        tk.Entry(veri_frame, textvariable=self.veri_yolu, width=50).pack(side="left", padx=(0, 10), fill="x", expand=True)
        ttk.Button(veri_frame, text="Dosya Seç", command=self.veri_sec).pack(side="right")

        self.progress = ttk.Progressbar(main_frame, orient="horizontal", length=100, mode="determinate")
        self.progress.pack(fill="x", pady=10)

        self.log_alani = scrolledtext.ScrolledText(main_frame, height=15, font=("Consolas", 10), state="disabled", bg="#1e1e1e", fg="#d4d4d4")
        self.log_alani.pack(fill="both", expand=True, pady=10)
        
        self.log_alani.tag_config("info", foreground="#569cd6")
        self.log_alani.tag_config("success", foreground="#4af626")
        self.log_alani.tag_config("warning", foreground="#ce9178")
        self.log_alani.tag_config("error", foreground="#f44747")
        self.log_alani.tag_config("title", foreground="#c586c0", font=("Consolas", 10, "bold"))

        btn_frame = tk.Frame(main_frame, bg="#f0f0f0")
        btn_frame.pack(fill="x", pady=(10, 0))

        self.baslat_btn = tk.Button(btn_frame, text="BİRLEŞTİRMEYİ BAŞLAT", bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"), 
                                    relief="flat", height=2, command=self.islem_baslat_thread)
        self.baslat_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.log_kaydet_btn = tk.Button(btn_frame, text="LOGLARI KAYDET", bg="#3498db", fg="white", font=("Segoe UI", 11, "bold"), 
                                    relief="flat", height=2, command=self.log_kaydet, state="disabled")
        self.log_kaydet_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))

    def log(self, mesaj, tag="info"):
        self.root.after(0, self._log_yaz, mesaj, tag)

    def _log_yaz(self, mesaj, tag):
        self.log_alani.config(state="normal")
        self.log_alani.insert(tk.END, f"> {mesaj}\n", tag)
        self.log_alani.see(tk.END)
        self.log_alani.config(state="disabled")

    def progress_guncelle(self, deger):
        self.root.after(0, self._progress_guncelle, deger)
        
    def _progress_guncelle(self, deger):
        self.progress["value"] = deger

    def yapi_sec(self):
        dosya = filedialog.askopenfilename(filetypes=[("SQL Dosyaları", "*.sql")])
        if dosya: self.yapi_yolu.set(dosya)

    def veri_sec(self):
        dosya = filedialog.askopenfilename(filetypes=[("SQL Dosyaları", "*.sql")])
        if dosya: self.veri_yolu.set(dosya)

    def log_kaydet(self):
        dosya = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Metin Dosyaları", "*.txt")], title="Logları Kaydet")
        if dosya:
            with open(dosya, "w", encoding="utf-8") as f:
                f.write(self.log_alani.get("1.0", tk.END))
            messagebox.showinfo("Başarılı", "Loglar başarıyla kaydedildi.")

    def islem_baslat_thread(self):
        if not self.yapi_yolu.get() or not self.veri_yolu.get():
            messagebox.showwarning("Uyarı", "Lütfen her iki dosyayı da seçin!")
            return
        
        if self.islem_devam_ediyor: return
        
        self.islem_devam_ediyor = True
        self.baslat_btn.config(state="disabled", bg="#95a5a6")
        self.log_kaydet_btn.config(state="disabled", bg="#95a5a6")
        
        self.log_alani.config(state="normal")
        self.log_alani.delete("1.0", tk.END)
        self.log_alani.config(state="disabled")

        t = threading.Thread(target=self.islem_gerceklestir)
        t.start()

    def islem_gerceklestir(self):
        yapi_file = self.yapi_yolu.get()
        veri_file = self.veri_yolu.get()
        cikti_file = os.path.join(os.path.dirname(yapi_file), "BIRLESTIRILMIS_VERITABANI.sql")

        self.progress_guncelle(0)

        try:
            hedef_tablolar = set()
            
            # Regex güncellemeleri: INSERT IGNORE veya REPLACE INTO gibi durumları da yakalamak için geliştirildi.
            tablo_pattern = re.compile(r'^\s*CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`"\[]?([a-zA-Z0-9_]+)[`"\]]?', re.IGNORECASE)
            insert_pattern = re.compile(r'^\s*(?:INSERT(?:\s+IGNORE)?|REPLACE)\s+INTO\s+[`"\[]?([a-zA-Z0-9_]+)[`"\]]?', re.IGNORECASE)

            # --- 1. TABLO İSİMLERİNİ TARA ---
            self.log("Aşama 1: Yeni şema taranıyor...", "title")
            with open(yapi_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    match = tablo_pattern.search(line)
                    if match: 
                        hedef_tablolar.add(match.group(1).lower())
            
            self.log(f"Toplam {len(hedef_tablolar)} adet tablo yapısı bulundu.", "success")
            
            tablo_istatistikleri = {tablo: 0 for tablo in hedef_tablolar}
            atlanilan_tablolar = set()
            toplam_insert_sayisi = 0

            # --- 2. YAZMA VE BİRLEŞTİRME İŞLEMİ ---
            with open(cikti_file, 'w', encoding='utf-8') as f_out:
                f_out.write("SET FOREIGN_KEY_CHECKS = 0;\nSET AUTOCOMMIT = 0;\nSTART TRANSACTION;\n\n")
                
                # YENİ DOSYADAN *SADECE TABLO YAPISINI* AL, VERİLERİ (INSERTLERİ) SİL.
                self.log("Aşama 2: Yeni dosyadan SADECE YAPI (Tablolar) kopyalanıyor, içindeki veriler siliniyor...", "title")
                with open(yapi_file, 'r', encoding='utf-8', errors='ignore') as f_in:
                    is_skipping_new_insert = False
                    for line in f_in:
                        # Eğer çok satırlı bir INSERT bloğunu siliyorsak
                        if is_skipping_new_insert:
                            if line.strip().endswith(';'):
                                is_skipping_new_insert = False
                            continue # Bu satırı çıktıya yazmadan atla
                        
                        # Yeni bir INSERT başlıyorsa
                        match = insert_pattern.match(line)
                        if match:
                            is_skipping_new_insert = True
                            if line.strip().endswith(';'): # Tek satırlık INSERT ise hemen kapat
                                is_skipping_new_insert = False
                            continue # Bu satırı çıktıya yazmadan atla
                        
                        # LOCK TABLES ve UNLOCK TABLES komutlarını da atlıyoruz (veri olmadığı için gereksizler)
                        if line.strip().upper().startswith("LOCK TABLES") or line.strip().upper().startswith("UNLOCK TABLES"):
                            continue

                        # Kalan her şey (CREATE TABLE, DROP TABLE, ALTER vs.) yapıya aittir, yazdırılır.
                        f_out.write(line)
                
                f_out.write("\n\n-- ========================================== --\n")
                f_out.write("-- ESKI VERITABANINDAN AKTARILAN VERILER BÖLÜMÜ --\n")
                f_out.write("-- ========================================== --\n\n")

                # ESKİ DOSYADAN *SADECE VERİLERİ (INSERTLERİ)* AL
                self.log("Aşama 3: Eski dosyadan SADECE VERİLER (Insert) ayıklanıyor...", "title")
                dosya_boyutu = os.path.getsize(veri_file)
                okunan_boyut = 0
                son_yuzde = -1

                with open(veri_file, 'r', encoding='utf-8', errors='ignore') as f_data:
                    is_insert_block = False
                    hedef_tabloya_yaziliyor = False

                    for line in f_data:
                        okunan_boyut += len(line)
                        
                        if not is_insert_block:
                            match = insert_pattern.match(line)
                            if match:
                                is_insert_block = True
                                tablo_adi = match.group(1).lower()
                                
                                # Eğer insert yapılan tablo yeni yapımızda (hedef_tablolar) varsa yazıyoruz
                                if tablo_adi in hedef_tablolar:
                                    hedef_tabloya_yaziliyor = True
                                    f_out.write(line)
                                    tablo_istatistikleri[tablo_adi] += 1
                                    toplam_insert_sayisi += 1
                                else:
                                    # Eski tabloda var ama yeni tabloda yoksa çöpe atıyoruz
                                    hedef_tabloya_yaziliyor = False
                                    atlanilan_tablolar.add(tablo_adi)
                                
                                if line.strip().endswith(';'):
                                    is_insert_block = False
                                    hedef_tabloya_yaziliyor = False
                                    
                        else:
                            # Çok satırlı Insert bloğu içindeysek ve tablo geçerliyse yaz
                            if hedef_tabloya_yaziliyor:
                                f_out.write(line)
                            
                            if line.strip().endswith(';'):
                                is_insert_block = False
                                hedef_tabloya_yaziliyor = False
                        
                        # İlerleme Çubuğu Güncellemesi
                        yuzde = int((okunan_boyut / dosya_boyutu) * 100)
                        if yuzde > son_yuzde:
                            self.progress_guncelle(yuzde)
                            son_yuzde = yuzde
                
                f_out.write("\nCOMMIT;\nSET FOREIGN_KEY_CHECKS = 1;")

            # --- 3. DETAYLI RAPORLAMA ---
            self.log("\n================ DETAYLI RAPOR ================", "title")
            
            self.log("[+] Veri Aktarılan Tablolar:", "success")
            veri_eklenen_sayisi = 0
            for tablo, miktar in tablo_istatistikleri.items():
                if miktar > 0:
                    self.log(f"    - {tablo}: {miktar} satır/blok (INSERT) eklendi.", "info")
                    veri_eklenen_sayisi += 1
            if veri_eklenen_sayisi == 0: self.log("    (Hiçbir tabloya veri eklenemedi)", "warning")

            self.log("\n[-] Boş Kalan Tablolar (Veri Bulunamadı):", "warning")
            bos_tablo_sayisi = 0
            for tablo, miktar in tablo_istatistikleri.items():
                if miktar == 0:
                    self.log(f"    - {tablo}", "warning")
                    bos_tablo_sayisi += 1
            if bos_tablo_sayisi == 0: self.log("    (Tüm tablolara veri eklendi)", "success")

            if atlanilan_tablolar:
                self.log("\n[!] Atlanan Tablolar (Eski dosyada var, Yeni yapıda yok!):", "error")
                for tablo in atlanilan_tablolar:
                    self.log(f"    - {tablo} (Bu tablonun verileri çöpe gitti)", "error")
            
            self.log("\n===============================================", "title")
            self.log(f"İŞLEM TAMAMLANDI! Toplam {toplam_insert_sayisi} veri satırı aktarıldı.", "success")
            self.log(f"Çıktı Dosyası: {cikti_file}", "info")
            
            self.root.after(0, lambda: messagebox.showinfo("Mükemmel", "Sadece YENİ tablo yapıları ve Sadece ESKİ veriler başarıyla birleştirildi."))

        except Exception as e:
            self.log(f"KRİTİK HATA: {str(e)}", "error")
            self.root.after(0, lambda: messagebox.showerror("Hata", f"İşlem sırasında bir hata oluştu:\n{e}"))
        
        finally:
            self.islem_devam_ediyor = False
            self.root.after(0, self._islem_bitti_gui)

    def _islem_bitti_gui(self):
        self.baslat_btn.config(state="normal", bg="#2ecc71")
        self.log_kaydet_btn.config(state="normal", bg="#3498db")
        self.progress_guncelle(100)

if __name__ == "__main__":
    root = tk.Tk()
    app = SQLMergerGUI(root)
    root.mainloop()