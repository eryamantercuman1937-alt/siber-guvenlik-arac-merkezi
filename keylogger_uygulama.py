import tkinter as tk
from tkinter import scrolledtext
import psutil
from datetime import datetime
import os

kendi_pid = os.getpid()
SUPHELI_KELIMELER = ["keylogger", "pynput", "hook", "logger", "klavye"]


def taramayi_baslat():
    sonuc_alani.delete(1.0, tk.END)
    zaman = datetime.now().strftime("%H:%M:%S")
    sonuc_alani.insert(tk.END, f"[{zaman}] Sistem süreçleri taranıyor...\n")
    sonuc_alani.insert(tk.END, "-" * 55 + "\n")

    supheli_sayisi = 0

    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            surec_adi = proc.info['name'] or ""
            komut_satiri = " ".join(proc.info['cmdline'] or []).lower()

            # Kendi sürecimizi ve kendi analiz dosyalarımızı atla
            if (
                proc.info['pid'] == kendi_pid
                or "keylogger_uygulama" in komut_satiri
                or "keylogger_analizi" in komut_satiri
            ):
                continue

            for kelime in SUPHELI_KELIMELER:
                if kelime in komut_satiri:
                    sonuc_alani.insert(tk.END, f"\n[!] UYARI: Şüpheli Süreç!\n")
                    sonuc_alani.insert(tk.END, f"    PID  : {proc.info['pid']} | Ad: {surec_adi}\n")
                    sonuc_alani.insert(tk.END, f"    Komut: {komut_satiri}\n")
                    supheli_sayisi += 1
                    break

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    sonuc_alani.insert(tk.END, "\n" + "-" * 55 + "\n")
    if supheli_sayisi == 0:
        ozet = "Temiz (Şüpheli süreç bulunamadı)"
        sonuc_alani.insert(tk.END, f"[✓] {ozet}\n")
    else:
        ozet = f"{supheli_sayisi} adet şüpheli süreç tespit edildi"
        sonuc_alani.insert(tk.END, f"[!] Toplam {ozet}.\n")

    # Varsa siber_panel.py Geçmiş Analizler ekranına otomatik kaydet
    try:
        from gecmis_kayit import analiz_kaydet
        analiz_kaydet("keylogger", "Sistem Süreçleri (RAM/PID)", ozet)
    except Exception:
        pass


# --- ARAYÜZ ---
pencere = tk.Tk()
pencere.title("Keylogger Tespit ve Analiz Sistemi")
pencere.geometry("680x440")
pencere.configure(bg="#0f172a")

tk.Label(
    pencere, text="🛡️ Keylogger Tespit Aracı",
    bg="#0f172a", fg="#38bdf8", font=("Segoe UI", 14, "bold")
).pack(pady=(14, 4))

tk.Button(
    pencere, text="▶ Taramayı Başlat",
    bg="#22c55e", fg="#0f172a", font=("Segoe UI", 10, "bold"),
    bd=0, padx=18, pady=8, cursor="hand2",
    command=taramayi_baslat
).pack(pady=8)

sonuc_alani = scrolledtext.ScrolledText(
    pencere, width=76, height=18,
    bg="#1e293b", fg="#f1f5f9", font=("Consolas", 9),
    bd=0, padx=10, pady=10
)
sonuc_alani.pack(padx=16, pady=(6, 16), fill="both", expand=True)

pencere.mainloop()
