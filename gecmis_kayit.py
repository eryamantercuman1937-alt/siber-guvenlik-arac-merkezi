import json
import os
from datetime import datetime

LOG_KLASORU = "logs"

def analiz_kaydet(arac_adi, hedef, ozet_sonuc):
    """Yapılan analizi tarih-saat ile yerel JSON dosyasına kaydeder (Offline)."""
    os.makedirs(LOG_KLASORU, exist_ok=True)
    dosya_yolu = os.path.join(LOG_KLASORU, f"{arac_adi}_history.json")

    yeni_kayit = {
        "tarih": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "hedef": hedef,
        "sonuc": ozet_sonuc
    }

    gecmis = []
    if os.path.exists(dosya_yolu):
        try:
            with open(dosya_yolu, "r", encoding="utf-8") as f:
                gecmis = json.load(f)
        except (json.JSONDecodeError, OSError):
            gecmis = []

    gecmis.insert(0, yeni_kayit)  # En yeni analiz en üstte görünsün

    with open(dosya_yolu, "w", encoding="utf-8") as f:
        json.dump(gecmis, f, ensure_ascii=False, indent=2)

def gecmisi_getir(arac_adi):
    """Seçilen aracın geçmiş analiz kayıtlarını liste olarak döndürür."""
    dosya_yolu = os.path.join(LOG_KLASORU, f"{arac_adi}_history.json")
    if not os.path.exists(dosya_yolu):
        return []
    try:
        with open(dosya_yolu, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []