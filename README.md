# Sigara Sayacı (Python Web Uygulaması)

Programlamaya Giriş dersi kapsamında geliştirilen, tek kullanıcılı ve yerel JSON kalıcılığına dayalı sigara tüketim takip uygulaması.

## Özellikler
- **Günlük Sayaç ve Sınır Takibi:** Bugün içilen dal sayısını ve o güne ait sınırı görsel ilerleme çubuğuyla gösterir.
- **+1 / -1 İşlemleri:** Sayaç `0` değerinin altına düşmez; yeni bir güne geçildiğinde o anki güncel sınır yeni güne kopyalanır.
- **Tarihsel Bütünlük:** Ayarlar güncellendiğinde geçmiş günlerin `sinir` kayıtları değiştirilmez.
- **Anlık Özetler:** Haftalık (Pazartesi–Pazar ISO takvim haftası) ve aylık toplamlar `database.json` içinde ayrı tutulmaz, her sayfa yüklemesinde `datetime` modülüyle dinamik hesaplanır.

## Proje Yapısı
- `database.json` — Ham JSON veri deposu (ilk çalıştırmada otomatik oluşur)
- `database.py` — JSON okuma/yazma ve varsayılan şablon yönetimi
- `main.py` — İş mantığı, tarih/gruplama hesapları ve Flask web sunucusu
- `templates/index.html` — Tek sayfalık kontrol paneli ve sekmeli geçmiş tablosu

## Kurulum ve Çalıştırma
```bash
pip install -r requirements.txt
python main.py
```
Uygulama çalıştırıldıktan sonra tarayıcıda `http://127.0.0.1:5000` adresine gidin.

## Yapay Zeka Kullanımı
Geliştirme sürecinde yapay zeka araçlarından mimari katman ayrımı, ISO 8601 tarih/hafta gruplama algoritmalarının doğrulanması, PRG (Post/Redirect/Get) yönlendirme deseni ve uç durum testlerinin (0 altı engeli, geçmiş sınırların korunması) tasarlanması aşamalarında destek alınmıştır.

# sigara-sayaci-python