import tkinter as tk
from tkinter import scrolledtext, messagebox
import socket
import threading
from datetime import datetime

# Bilinen yaygın portların servis isimleri
BILINEN_PORTLAR = {
    21: "FTP (Dosya Transfer)",
    22: "SSH (Güvenli Uzak Bağlantı)",
    23: "Telnet (Şifresiz Uzak Bağlantı)",
    25: "SMTP (E-posta Gönderim)",
    53: "DNS (Alan Adı Sistemi)",
    80: "HTTP (Web Sitesi)",
    110: "POP3 (E-posta Alma)",
    135: "RPC (Windows Servisi)",
    139: "NetBIOS (Dosya Paylaşımı)",
    143: "IMAP (E-posta)",
    443: "HTTPS (Güvenli Web Sitesi)",
    445: "SMB (Ağ Paylaşımı)",
    3306: "MySQL (Veritabanı)",
    3389: "RDP (Uzak Masaüstü)",
    8080: "HTTP-Alt (Alternatif Web/Proxy)"
}

tarama_devam_ediyor = False

def port_tara_islemi(hedef, baslangic, bitis):
    global tarama_devam_ediyor
    acik_port_sayisi = 0

    try:
        hedef_ip = socket.gethostbyname(hedef)
    except socket.gaierror:
        sonuc_alani.insert(tk.END, f"[!] Hata: '{hedef}' adresi çözümlenemedi.\n")
        durum_etiketi.config(text="Durum: Hatalı Hedef Adresi", fg="#e74c3c")
        tara_butonu.config(state=tk.NORMAL, text="Taramayı Başlat")
        tarama_devam_ediyor = False
        return

    zaman = datetime.now().strftime('%H:%M:%S')
    sonuc_alani.insert(tk.END, f"[{zaman}] Hedef: {hedef} ({hedef_ip})\n")
    sonuc_alani.insert(tk.END, f"[*] Port Aralığı: {baslangic} - {bitis}\n")
    sonuc_alani.insert(tk.END, "-" * 58 + "\n")

    for port in range(baslangic, bitis + 1):
        if not tarama_devam_ediyor:
            break
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.3)  # Hızlı tarama için zaman aşımı
            sonuc = sock.connect_ex((hedef_ip, port))
            if sonuc == 0:
                servis = BILINEN_PORTLAR.get(port, "Bilinmeyen Servis")
                sonuc_alani.insert(tk.END, f"[+] AÇIK PORT: {port:<5} -> {servis}\n")
                sonuc_alani.see(tk.END)
                acik_port_sayisi += 1
            sock.close()
        except Exception:
            continue

    sonuc_alani.insert(tk.END, "-" * 58 + "\n")
    if acik_port_sayisi == 0:
        sonuc_alani.insert(tk.END, "[-] Bu aralıkta açık port bulunamadı.\n")
        durum_etiketi.config(text="Durum: Tarama Bitti (Açık port yok)", fg="#2ecc71")
    else:
        sonuc_alani.insert(tk.END, f"[!] Tarama tamamlandı. Toplam {acik_port_sayisi} açık port tespit edildi.\n")
        durum_etiketi.config(text=f"Durum: {acik_port_sayisi} Açık Port Bulundu!", fg="#f39c12")

    tara_butonu.config(state=tk.NORMAL, text="Taramayı Başlat")
    tarama_devam_ediyor = False

def taramayi_baslat():
    global tarama_devam_ediyor
    hedef = hedef_giris.get().strip()
    try:
        baslangic = int(baslangic_giris.get().strip())
        bitis = int(bitis_giris.get().strip())
        if baslangic < 1 or bitis > 65535 or baslangic > bitis:
            raise ValueError
    except ValueError:
        messagebox.showerror("Hatalı Giriş", "Lütfen geçerli bir port aralığı girin (1 - 65535).")
        return

    if not hedef:
        messagebox.showerror("Hatalı Giriş", "Lütfen bir IP adresi veya domain girin.")
        return

    sonuc_alani.delete(1.0, tk.END)
    tara_butonu.config(state=tk.DISABLED, text="Taranıyor...")
    durum_etiketi.config(text="Durum: Portlar taranıyor...", fg="#f39c12")
    tarama_devam_ediyor = True

    # Arayüzün donmaması için taramayı arka planda (thread) başlat
    t = threading.Thread(target=port_tara_islemi, args=(hedef, baslangic, bitis), daemon=True)
    t.start()

# --- PENCERE TASARIMI ---
pencere = tk.Tk()
pencere.title("Ağ ve Port Analiz Aracı v1.0")
pencere.geometry("620x500")
pencere.configure(bg="#1e1e1e")

baslik = tk.Label(pencere, text="🌐 Ağ Tarayıcısı ve Port Analiz Aracı", font=("Arial", 14, "bold"), bg="#1e1e1e", fg="#ffffff")
baslik.pack(pady=12)

# Giriş Alanları Çerçevesi
giris_cerceve = tk.Frame(pencere, bg="#1e1e1e")
giris_cerceve.pack(pady=5)

tk.Label(giris_cerceve, text="Hedef IP / Adres:", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7").grid(row=0, column=0, padx=5, pady=5, sticky="e")
hedef_giris = tk.Entry(giris_cerceve, width=22, font=("Consolas", 10), bg="#2c2c2c", fg="white", insertbackground="white")
hedef_giris.insert(0, "127.0.0.1")  # Varsayılan: Kendi bilgisayarın
hedef_giris.grid(row=0, column=1, padx=5, pady=5)

tk.Label(giris_cerceve, text="Port Aralığı:", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7").grid(row=1, column=0, padx=5, pady=5, sticky="e")
aralik_cerceve = tk.Frame(giris_cerceve, bg="#1e1e1e")
aralik_cerceve.grid(row=1, column=1, sticky="w", padx=5)

baslangic_giris = tk.Entry(aralik_cerceve, width=8, font=("Consolas", 10), bg="#2c2c2c", fg="white", insertbackground="white")
baslangic_giris.insert(0, "1")
baslangic_giris.pack(side=tk.LEFT)

tk.Label(aralik_cerceve, text=" - ", bg="#1e1e1e", fg="white").pack(side=tk.LEFT)

bitis_giris = tk.Entry(aralik_cerceve, width=8, font=("Consolas", 10), bg="#2c2c2c", fg="white", insertbackground="white")
bitis_giris.insert(0, "1024")
bitis_giris.pack(side=tk.LEFT)

# Buton
tara_butonu = tk.Button(pencere, text="Taramayı Başlat", font=("Arial", 11, "bold"), bg="#2980b9", fg="white", padx=20, pady=7, cursor="hand2", command=taramayi_baslat)
tara_butonu.pack(pady=10)

# Durum Etiketi
durum_etiketi = tk.Label(pencere, text="Durum: Bekleniyor...", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7")
durum_etiketi.pack(pady=2)

# Sonuç Ekranı
sonuc_alani = scrolledtext.ScrolledText(pencere, width=70, height=16, bg="#121212", fg="#00ff00", font=("Consolas", 9), insertbackground="white")
sonuc_alani.pack(pady=10, padx=15)

pencere.mainloop()