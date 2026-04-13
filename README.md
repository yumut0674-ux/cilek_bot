# Cilek Sulama Takip Telegram Botu

Bu proje, saksida yetistirilen cilek icin sulama takibi yapmanizi saglayan basit ve moduler bir Telegram botudur.

## Ozellikler

- `/start`: Botun ne yaptigini anlatir.
- `/yardim`: Komut listesini gosterir.
- `/suladim`: Mevcut tarih/saat ile sulama kaydi olusturur.
- `/hatirlat X`: X gun sonraya tek seferlik hatirlatma kurar.
- `/grafik`: Gunluk sulama olaylarini PNG grafik olarak gonderir.
- Tum veriler JSON dosyasinda tutulur.
- Arka planda scheduler ile hatirlatma kontrolu yapilir.

## Proje Yapisi

- `main.py`
- `config.py`
- `bot/handlers.py`
- `bot/storage.py`
- `bot/scheduler.py`
- `bot/chart.py`
- `data/reminders.json`
- `requirements.txt`

## Gereksinimler

- Python 3.10+
- Telegram bot token (BotFather ile alin)

## Kurulum (Windows)

1. Proje klasorune girin.
2. Sanal ortam olusturun:

   python -m venv .venv

3. Sanal ortami aktif edin:

   .\\.venv\\Scripts\\activate

4. Paketleri kurun:

   pip install -r requirements.txt

5. Ortam dosyasini olusturun:

   copy .env.example .env

6. `.env` icindeki `BOT_TOKEN` degerini kendi tokeniniz ile degistirin.

## Calistirma

1. Sanal ortam aktifken:

   python main.py

2. Telegram'da bota su komutlari gonderin:

   /start
   /yardim
   /suladim
   /hatirlat 3
   /grafik

## JSON Veri Formati

`data/reminders.json` icindeki yapi kullanici bazlidir:

{
  "users": {
    "123456789": {
      "chat_id": 123456789,
      "sulama_gecmisi": ["2026-04-13T10:30:00+03:00"],
      "aktif_hatirlatma_gun": 3,
      "sonraki_hatirlatma_zamani": "2026-04-16T10:30:00+03:00"
    }
  }
}

## EXE'ye Cevirme (PyInstaller)

Sanal ortam aktifken asagidaki komutu calistirin:

pyinstaller --onefile --name CilekSulamaBot --add-data "data;data" main.py

Notlar:

- EXE ciktisi `dist/CilekSulamaBot.exe` altinda olusur.
- EXE ile calistirirken `.env` dosyasi EXE'nin bulundugu dizinde olmali veya ayni klasore kopyalanmalidir.
- Ilk calistirmada `data/reminders.json` yoksa otomatik olusturulur.

## AWS Linux'a Tasima Notu

Kod moduler ve dosya tabanli oldugu icin Linux sunucuya tasimak kolaydir:

- Python ve bagimliliklari kurun.
- `.env` dosyasini olusturun.
- `python main.py` ile calistirin.
- Isterseniz systemd servisi ile arka planda yonetin.

## Hata Yonetimi

- JSON bozulursa dosyanin yedegi `data/reminders.corrupt.<timestamp>.json` olarak alinip temiz bir dosya ile devam edilir.
- Global Telegram error handler ile beklenmeyen hatalar loglanir ve kullaniciya dostu mesaj donulur.
