import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
import json
import subprocess
import sys
from datetime import datetime

# --- RENK PALETİ (Koyu Siber Güvenlik Teması) ---
BG_ANA = "#0f172a"
BG_PANEL = "#1e293b"
BG_CARD = "#1b263b"
BG_SIDEBAR = "#0b1120"
BORDER = "#334155"
YAZI = "#f1f5f9"
SOLUK = "#94a3b8"
VURGU = "#38bdf8"
YESIL = "#22c55e"
SARI = "#f59e0b"
KIRMIZI = "#ef4444"

LOG_KLASORU = "logs"

# BURADAKİ "dosya" ADLARINI KENDİ KLASÖRÜNDEKİ GERÇEK .py İSİMLERİYLE EŞLEŞTİR
ARACLAR = [
    {
        "id": "keylogger",
        "ad": "Keylogger Tespit Aracı",
        "dosya": "keylogger_uygulama.py",
        "mod": "%100 Çevrimdışı",
        "nereye_bakiyor": "Çalışan süreçler (RAM / PID), şüpheli arka plan işlemleri, Windows Başlangıç (Startup / Registry) kayıtları.",
        "nasil_calisir": "Sistemdeki aktif süreçleri ve başlangıç girdilerini yerel imza/davranış kurallarıyla karşılaştırır, internet gerektirmez.",
        "cikti": "Şüpheli süreç adı, PID, risk durumu ve tarih-saat."
    },
    {
        "id": "port_scan",
        "ad": "Ağ / Port Tarayıcı",
        "dosya": "port_tarayici_uygulama.py",
        "mod": "%100 Çevrimdışı (LAN)",
        "nereye_bakiyor": "127.0.0.1 (localhost), yerel ağ (192.168.x.x) ve belirlenen TCP port aralıkları.",
        "nasil_calisir": "Socket bağlantıları ile belirtilen portların açık/kapalı durumunu yerel ağ üzerinde kontrol eder.",
        "cikti": "Hedef IP, açık port numaraları, servis adları ve tarih-saat."
    },
    {
        "id": "password",
        "ad": "Parola Gücü Denetleyici",
        "dosya": "parola_kontrol.py",
        "mod": "Kısmi İnternet",
        "nereye_bakiyor": "Yerel parola kuralları (uzunluk, karakter çeşitliliği, entropi) ve yaygın parola listesi (.txt).",
        "nasil_calisir": "Temel güç analizi çevrimdışı yapılır. İnternet sadece isteğe bağlı sızıntı kontrolünde kullanılır.",
        "cikti": "Güç skoru, uzunluk, uyarılar (parolanın kendisi ASLA kaydedilmez)."
    },
    {
        "id": "fim",
        "ad": "Dosya Bütünlük İzleyici (FIM)",
        "dosya": "dosya_izleyici.py",
        "mod": "%100 Çevrimdışı",
        "nereye_bakiyor": "Seçilen hedef klasör ve alt dosyalar; SHA-256 hash değeri, boyut ve son değişim tarihi.",
        "nasil_calisir": "Önceki SHA-256 özetleriyle yeni özetleri karşılaştırarak izinsiz değişiklikleri yakalar.",
        "cikti": "Taranan klasör, değişen/eklenen/silinen dosya yolları ve tarih-saat."
    },
    {
        "id": "header",
        "ad": "Web Başlık Analizcisi",
        "dosya": "baslik_analiz.py",
        "mod": "Kısmi İnternet",
        "nereye_bakiyor": "Localhost veya girilen URL HTTP Response Header'ları (CSP, HSTS, X-Frame-Options) / yerel .txt çıktı.",
        "nasil_calisir": "Çevrimdışı modda yapıştırılan başlık metnini analiz eder; internet varsa canlı yanıt başlıklarını çeker.",
        "cikti": "Hedef URL/dosya, eksik güvenlik başlıkları ve öneriler."
    }
]

# 3. Sekme: Kullanıcı Dostu Siber Güvenlik Rehberi
REHBER_KARTLARI = [
    (
        "⌨️ Keylogger Nedir, Nasıl Korunulur?",
        "Klavye tuş vuruşlarını gizlice kaydeden zararlı yazılımlardır. Bilinmeyen kaynaklardan dosya indirmemek ve düzenli süreç taraması yapmak en etkili önlemdir."
    ),
    (
        "🌐 Açık Port Ne Anlama Gelir?",
        "Açık bir port, bilgisayarınızda dışarıdan bağlantı kabul eden bir servisin çalıştığını gösterir. Kullanılmayan servisleri kapatmak saldırı yüzeyini küçültür."
    ),
    (
        "🔑 Güçlü Parola Formülü",
        "En az 12 karakter, büyük/küçük harf, rakam ve sembol içeren; tahmin edilmesi zor ama sizin hatırlayabileceğiniz bir parola cümlesi kullanın."
    ),
    (
        "🛡️ Dosya Bütünlüğü (SHA-256)",
        "Bir dosyanın dijital parmak izidir. Dosyada tek bir nokta bile değişse SHA-256 değeri tamamen değişir; böylece izinsiz müdahaleler anında yakalanır."
    ),
    (
        "🔒 Web Güvenlik Başlıkları",
        "HSTS, CSP ve X-Frame-Options gibi başlıklar tarayıcıya nasıl güvenli davranacağını söyler ve sahte çerçeveleme (Clickjacking) gibi saldırıları engeller."
    )
]


def gecmisi_oku(arac_id=None):
    os.makedirs(LOG_KLASORU, exist_ok=True)
    tum_kayitlar = []
    for dosya in os.listdir(LOG_KLASORU):
        if dosya.endswith("_history.json"):
            arac = dosya.replace("_history.json", "")
            if arac_id and arac != arac_id:
                continue
            yol = os.path.join(LOG_KLASORU, dosya)
            try:
                with open(yol, "r", encoding="utf-8") as f:
                    veriler = json.load(f)
                    for v in veriler:
                        tum_kayitlar.append((
                            arac,
                            v.get("tarih", "-"),
                            v.get("hedef", "-"),
                            v.get("sonuc", "-")
                        ))
            except Exception:
                pass
    tum_kayitlar.sort(key=lambda x: x[1], reverse=True)
    return tum_kayitlar


def araci_calistir(arac_ad, dosya_adi):
    tam_yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), dosya_adi)
    if not os.path.exists(tam_yol):
        messagebox.showerror(
            "Dosya Bulunamadı",
            f"'{dosya_adi}' dosyası bulunamadı!\nKlasör: {os.path.dirname(tam_yol)}"
        )
        return
    try:
        subprocess.Popen(
            [sys.executable, tam_yol],
            cwd=os.path.dirname(tam_yol),
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )
    except Exception as e:
        messagebox.showerror("Çalıştırma Hatası", f"Araç başlatılamadı:\n{e}")


def rapor_penceresi_ac(baslik, icerik, dosya_adi):
    rapor_pencere = tk.Toplevel()
    rapor_pencere.title(f"📄 {baslik}")
    rapor_pencere.geometry("720x480")
    rapor_pencere.configure(bg=BG_ANA)

    tk.Label(
        rapor_pencere, text=f"📄 {baslik}",
        bg=BG_ANA, fg=VURGU, font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", padx=18, pady=(14, 6))

    metin_alani = scrolledtext.ScrolledText(
        rapor_pencere, bg=BG_PANEL, fg=YAZI,
        font=("Consolas", 9), bd=0, padx=12, pady=12, wrap="word"
    )
    metin_alani.pack(fill="both", expand=True, padx=18, pady=6)
    metin_alani.insert("1.0", icerik)
    metin_alani.config(state="disabled")

    def txt_kaydet():
        os.makedirs(LOG_KLASORU, exist_ok=True)
        yol = os.path.join(LOG_KLASORU, dosya_adi)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(icerik)
        messagebox.showinfo("Kaydedildi", f"Rapor kaydedildi:\n{os.path.abspath(yol)}", parent=rapor_pencere)

    alt_bar = tk.Frame(rapor_pencere, bg=BG_ANA)
    alt_bar.pack(fill="x", padx=18, pady=(6, 14))

    tk.Button(
        alt_bar, text="💾 .txt Olarak Kaydet",
        bg=YESIL, fg="#0f172a", font=("Segoe UI", 9, "bold"),
        bd=0, padx=14, pady=7, cursor="hand2", command=txt_kaydet
    ).pack(side="left")

    tk.Button(
        alt_bar, text="Kapat",
        bg="#334155", fg=YAZI, font=("Segoe UI", 9, "bold"),
        bd=0, padx=14, pady=7, cursor="hand2", command=rapor_pencere.destroy
    ).pack(side="right")


def tek_islem_raporu_ac(arac_id, tarih, hedef, sonuc):
    arac_bilgi = next((a for a in ARACLAR if a["id"] == arac_id), None)
    arac_ad = arac_bilgi["ad"] if arac_bilgi else arac_id
    guvenli_tarih = tarih.replace(":", "-").replace(" ", "_")
    dosya_adi = f"rapor_{arac_id}_{guvenli_tarih}.txt"

    satirlar = [
        "=" * 58,
        f"  TEKİL ANALİZ RAPORU - {arac_ad.upper()}",
        "=" * 58,
        f"  Tarih / Saat : {tarih}",
        f"  Araç         : {arac_ad}",
        f"  Hedef        : {hedef}",
        f"  Sonuç Özeti  : {sonuc}",
        ""
    ]
    if arac_bilgi:
        satirlar.extend([
            "  --- Araç Kapsamı ---",
            f"  Mod          : {arac_bilgi['mod']}",
            f"  Nereye Bakar : {arac_bilgi['nereye_bakiyor']}",
            f"  Yöntem       : {arac_bilgi['nasil_calisir']}",
        ])

    rapor_penceresi_ac(f"{arac_ad} ({tarih})", "\n".join(satirlar), dosya_adi)


def arac_raporu_ac(arac):
    kayitlar = gecmisi_oku(arac["id"])
    satirlar = [
        "=" * 58,
        f"  {arac['ad'].upper()} - KAPSAM & GEÇMİŞ RAPORU",
        f"  Tarih : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 58,
        f"  Dosya          : {arac['dosya']}",
        f"  Mod            : {arac['mod']}",
        f"  Nereye Bakıyor : {arac['nereye_bakiyor']}",
        f"  Nasıl Çalışır  : {arac['nasil_calisir']}",
        f"  Ürettiği Çıktı : {arac['cikti']}",
        "",
        "--- Bu Araca Ait Geçmiş Kayıtlar ---"
    ]
    if not kayitlar:
        satirlar.append("Henüz kayıtlı bir analiz bulunmuyor.")
    else:
        for _, tarih, hedef, sonuc in kayitlar:
            satirlar.append(f"[{tarih}] Hedef: {hedef} -> {sonuc}")

    rapor_penceresi_ac(f"{arac['ad']} Raporu", "\n".join(satirlar), f"{arac['id']}_rapor.txt")


class SiberPanelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Siber Güvenlik Araç Merkezi (Offline-First)")
        self.root.geometry("1120x700")
        self.root.configure(bg=BG_ANA)

        # Sol Menü
        self.sidebar = tk.Frame(root, bg=BG_SIDEBAR, width=235)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar, text="🛡️ SİBER GÜVENLİK\nARAÇ MERKEZİ",
            bg=BG_SIDEBAR, fg=VURGU, font=("Segoe UI", 12, "bold"), justify="center"
        ).pack(pady=(24, 12))

        tk.Label(
            self.sidebar, text="● Offline-First Hazır",
            bg=BG_SIDEBAR, fg=YESIL, font=("Segoe UI", 9, "bold")
        ).pack(pady=(0, 20))

        self.menu_btn("📊  Genel Bakış & Çalıştır", self.ekran_ozet)
        self.menu_btn("🕒  Geçmiş Analizler", self.ekran_gecmis)
        self.menu_btn("📘  Güvenlik Rehberi", self.ekran_rehber)

        # Sağ İçerik Alanı
        self.icerik = tk.Frame(root, bg=BG_ANA, padx=26, pady=22)
        self.icerik.pack(side="right", fill="both", expand=True)

        self.ekran_ozet()

    def menu_btn(self, text, komut):
        btn = tk.Button(
            self.sidebar, text=text, command=komut,
            bg=BG_SIDEBAR, fg=YAZI, activebackground=BG_PANEL, activeforeground=VURGU,
            bd=0, font=("Segoe UI", 10), anchor="w", padx=20, pady=12, cursor="hand2"
        )
        btn.pack(fill="x", pady=2)

    def icerik_temizle(self):
        for w in self.icerik.winfo_children():
            w.destroy()

    def ekran_ozet(self):
        self.icerik_temizle()
        tk.Label(
            self.icerik, text="Siber Güvenlik Kontrol Paneli",
            bg=BG_ANA, fg=YAZI, font=("Segoe UI", 18, "bold")
        ).pack(anchor="w")
        tk.Label(
            self.icerik, text="Araçları tek tıkla başlatabilir veya her aracın kendi raporunu görüntüleyebilirsiniz.",
            bg=BG_ANA, fg=SOLUK, font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(4, 14))

        offline_sayisi = sum(1 for a in ARACLAR if "100" in a["mod"])
        toplam_log = len(gecmisi_oku())
        istatistik_frame = tk.Frame(self.icerik, bg=BG_ANA)
        istatistik_frame.pack(fill="x", pady=(0, 14))

        for baslik, deger, renk in [
            ("Toplam Araç", str(len(ARACLAR)), VURGU),
            ("%100 Çevrimdışı", str(offline_sayisi), YESIL),
            ("Kısmi İnternet", str(len(ARACLAR) - offline_sayisi), SARI),
            ("Kayıtlı Analiz", str(toplam_log), YAZI),
        ]:
            kutu = tk.Frame(istatistik_frame, bg=BG_PANEL, padx=16, pady=10,
                            highlightbackground=BORDER, highlightthickness=1)
            kutu.pack(side="left", expand=True, fill="x", padx=5)
            tk.Label(kutu, text=deger, bg=BG_PANEL, fg=renk, font=("Segoe UI", 15, "bold")).pack(anchor="w")
            tk.Label(kutu, text=baslik, bg=BG_PANEL, fg=SOLUK, font=("Segoe UI", 8)).pack(anchor="w")

        kart_frame = tk.Frame(self.icerik, bg=BG_ANA)
        kart_frame.pack(fill="both", expand=True)

        for i, arac in enumerate(ARACLAR):
            row, col = divmod(i, 2)
            card = tk.Frame(kart_frame, bg=BG_CARD, padx=16, pady=14,
                            highlightbackground=BORDER, highlightthickness=1)
            card.grid(row=row, column=col, padx=7, pady=7, sticky="nsew")
            kart_frame.grid_columnconfigure(col, weight=1)

            tk.Label(card, text=arac["ad"], bg=BG_CARD, fg=VURGU,
                     font=("Segoe UI", 11, "bold")).pack(anchor="w")
            mod_renk = YESIL if "100" in arac["mod"] else SARI
            tk.Label(card, text=f"{arac['mod']}  •  {arac['dosya']}", bg=BG_CARD, fg=mod_renk,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(2, 6))
            tk.Label(card, text=f"Nereye bakar: {arac['nereye_bakiyor']}", bg=BG_CARD, fg=SOLUK,
                     font=("Segoe UI", 9), wraplength=370, justify="left").pack(anchor="w", pady=(0, 10))

            buton_frame = tk.Frame(card, bg=BG_CARD)
            buton_frame.pack(anchor="w")

            tk.Button(
                buton_frame, text="▶ Çalıştır",
                bg=YESIL, fg="#0f172a", activebackground="#16a34a",
                font=("Segoe UI", 9, "bold"), bd=0, padx=12, pady=6, cursor="hand2",
                command=lambda a=arac["ad"], d=arac["dosya"]: araci_calistir(a, d)
            ).pack(side="left", padx=(0, 8))

            tk.Button(
                buton_frame, text="📄 Araç Raporu",
                bg="#334155", fg=YAZI, activebackground="#475569",
                font=("Segoe UI", 9, "bold"), bd=0, padx=12, pady=6, cursor="hand2",
                command=lambda a=arac: arac_raporu_ac(a)
            ).pack(side="left")

    def ekran_gecmis(self):
        self.icerik_temizle()
        ust = tk.Frame(self.icerik, bg=BG_ANA)
        ust.pack(fill="x", pady=(0, 8))

        tk.Label(ust, text="Geçmiş Analiz Kayıtları (logs/)",
                 bg=BG_ANA, fg=YAZI, font=("Segoe UI", 16, "bold")).pack(side="left")

        tk.Button(
            ust, text="Logları Temizle", bg=KIRMIZI, fg=YAZI,
            font=("Segoe UI", 9, "bold"), bd=0, padx=12, pady=6, cursor="hand2",
            command=self.loglari_temizle
        ).pack(side="right")

        tk.Button(
            ust, text="📄 Seçili İşlemin Raporu", bg=VURGU, fg="#0f172a",
            font=("Segoe UI", 9, "bold"), bd=0, padx=12, pady=6, cursor="hand2",
            command=self.secili_raporu_ac
        ).pack(side="right", padx=8)

        tk.Label(
            self.icerik, text="İpucu: Bir işleme çift tıklayarak veya seçip yukarıdaki butona basarak sadece o işlemin raporunu açabilirsiniz.",
            bg=BG_ANA, fg=SOLUK, font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(0, 10))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=BG_PANEL, foreground=YAZI,
                        fieldbackground=BG_PANEL, rowheight=32, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#162032", foreground=VURGU,
                        font=("Segoe UI", 10, "bold"))

        self.log_tree = ttk.Treeview(self.icerik, columns=("arac", "tarih", "hedef", "sonuc"), show="headings")
        self.log_tree.heading("arac", text="Araç")
        self.log_tree.heading("tarih", text="Tarih / Saat")
        self.log_tree.heading("hedef", text="Hedef")
        self.log_tree.heading("sonuc", text="Sonuç Özeti")

        self.log_tree.column("arac", width=110)
        self.log_tree.column("tarih", width=150)
        self.log_tree.column("hedef", width=210)
        self.log_tree.column("sonuc", width=350)
        self.log_tree.pack(fill="both", expand=True)

        self.log_tree.bind("<Double-1>", lambda e: self.secili_raporu_ac())
        self.log_tablo_doldur()

    def secili_raporu_ac(self):
        secili = self.log_tree.selection()
        if not secili:
            messagebox.showinfo("Bilgi", "Lütfen listeden raporunu görmek istediğiniz bir işleme tıklayın.")
            return
        degerler = self.log_tree.item(secili[0], "values")
        tek_islem_raporu_ac(degerler[0], degerler[1], degerler[2], degerler[3])

    def log_tablo_doldur(self):
        for i in self.log_tree.get_children():
            self.log_tree.delete(i)
        for kayit in gecmisi_oku():
            self.log_tree.insert("", "end", values=kayit)

    def loglari_temizle(self):
        if messagebox.askyesno("Onay", "Tüm geçmiş analiz kayıtları silinsin mi?"):
            if os.path.exists(LOG_KLASORU):
                for dosya in os.listdir(LOG_KLASORU):
                    if dosya.endswith("_history.json"):
                        os.remove(os.path.join(LOG_KLASORU, dosya))
            self.log_tablo_doldur()

    def ekran_rehber(self):
        self.icerik_temizle()
        tk.Label(self.icerik, text="Siber Güvenlik Rehberi & İpuçları",
                 bg=BG_ANA, fg=YAZI, font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(self.icerik, text="Bu araçların neyi neden kontrol ettiğini ve nasıl güvende kalacağınızı kısaca öğrenin.",
                 bg=BG_ANA, fg=SOLUK, font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 16))

        for baslik, aciklama in REHBER_KARTLARI:
            kart = tk.Frame(self.icerik, bg=BG_PANEL, padx=18, pady=12,
                            highlightbackground=BORDER, highlightthickness=1)
            kart.pack(fill="x", pady=6)
            tk.Label(kart, text=baslik, bg=BG_PANEL, fg=VURGU,
                     font=("Segoe UI", 11, "bold")).pack(anchor="w")
            tk.Label(kart, text=aciklama, bg=BG_PANEL, fg=YAZI,
                     font=("Segoe UI", 9), wraplength=760, justify="left").pack(anchor="w", pady=(4, 0))


if __name__ == "__main__":
    root = tk.Tk()
    app = SiberPanelApp(root)
    root.mainloop()