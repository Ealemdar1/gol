# Gol Analiz — iddaa / futbol veri toplama ve kupon

`Okira59/Pyhton` deposundaki `gol/` klasöründen (commit geçmişiyle birlikte) taşındı.

Son 3 ayın maçlarını toplayıp gol/oran istatistikleri çıkarır, yaklaşan maçlar için kupon ve skor olasılıkları üretir.

**Panel (ücretsiz, 7/24):** https://ealemdar1.github.io/gol/ — GitHub Pages, `main` branch `/docs` klasöründen yayınlanır. Veri güncellenip push edildiğinde panel yenilenir.

| Script | Ne yapar |
|---|---|
| `iddaa_collect.py` | iddaa.com bülteninden maç programı + oranları ve son günlerin sonuçlarını `data/iddaa.json`'a ekler |
| `fs_collect.py` | Flashscore'dan lig sonuçlarını (İY/MS skorları) ve Bet365 / William Hill oranlarını `data/fs_matches.json`, `data/fs_odds.json`'a toplar (`--days N`) |
| `fs_upcoming.py` | Flashscore'dan önümüzdeki 36 saatin maçlarını ve oranlarını `data/fs_upcoming.json`'a yazar (İY/MS kuponları için) |
| `leagues.py` | Takip edilen liglerin listesi |
| `build.py` | `data/*.json` dosyalarından panelin okuduğu sade `matches.json` dosyasını üretir |
| `kupon.py` | Marjı temizlenmiş oran + geçmiş düzeltmesiyle olasılık hesaplayıp 2-4 maçlık kuponlar (Üst/Alt, İY/MS) üretir ve sonuçlandırır → `kuponlar.json`, `bulten.json` |
| `skor.py` | Oranlardan Poisson modeliyle İY / MS skor olasılıklarını hesaplar → `skorlar.json` |
| `docs/` | Panel (index.html, app.js) ve `docs/data/` çıktıları |

## Kurulum
```bash
pip install -r requirements.txt
```

## Çalıştırma (sırasıyla)
```bash
python iddaa_collect.py
python fs_collect.py --days 3
python fs_upcoming.py
python build.py docs/data/matches.json
python kupon.py
python skor.py
```

## Otomatik çalışma ve panel
- `.github/workflows/gol.yml` Türkiye saatiyle 02:17, 06:17, 10:17, 14:17, 18:17, 22:17'de tetiklenir (GitHub bazı run'ları geciktirebilir veya atlayabilir). Elle çalıştırma: Actions → "Gol Analiz Verisi" → Run workflow.
  Toplanan veri `data/`, panel verisi `docs/data/` klasörüne commit'lenir.
- Panel (GitHub Pages, `main` dalı `/docs`): https://ealemdar1.github.io/gol/

> `Okira59/toto` projesi `fs_collect.py`, `kupon.py`, `skor.py`, `leagues.py` modüllerinin bir kopyasını kullanır.
