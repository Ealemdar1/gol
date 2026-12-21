"""Geçmiş İY/MS 1/2 ve 2/1 istatistiklerini ve oran aralığı dağılımlarını, bültendeki yaklaşan maçlarla eşleştirerek docs/data/iyms_bulten.json üretir."""

import json
import os
import time

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
DOCS_DATA = os.path.join(BASE, "docs", "data")


def load_json(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def main():
    # Geçmiş maçları yükle (matches.json veya fs_matches + fs_odds + iddaa)
    matches_path = os.path.join(DOCS_DATA, "matches.json")
    bulten_path = os.path.join(DOCS_DATA, "bulten.json")
    
    if not os.path.exists(bulten_path):
        print("bulten.json bulunamadı önce kupon.py çalıştırılmalı.")
        return

    with open(bulten_path, encoding="utf-8") as f:
        bulten_data = json.load(f)
    
    bulten_matches = bulten_data.get("bulten", [])
    
    # Geçmiş maç verilerini yükle (matches.json rows)
    matches_data = load_json(matches_path)
    rows = matches_data.get("rows", [])
    
    # Geçmişte 1/2 ve 2/1 olan maçları ve oranlarını analiz et
    # 1/2: İY ev önde (fh > fa), MS deplasman kazandı (h < a)
    # 2/1: İY deplasman önde (fh < fa), MS ev kazandı (h > a)
    history_12 = []
    history_21 = []
    
    for r in rows:
        # r formatı: [src, id, ts, lg, h, a, fh, fa, hh, ha, odds]
        h, a, fh, fa, odds = r[4], r[5], r[6], r[7], r[10]
        if h is None or a is None or fh is None or fa is None:
            continue
        
        # İY/MS 1/2
        if fh > fa and h < a:
            history_12.append(odds)
        # İY/MS 2/1
        elif fh < fa and h > a:
            history_21.append(odds)

    print(f"Geçmiş maçlar: Toplam {len(rows)} | İY/MS 1/2: {len(history_12)} | İY/MS 2/1: {len(history_21)}")

    # Basit oran eşleştirme skoru: Bültendeki maçların oranları ile geçmişteki 1/2 ve 2/1 oran ortalamalarını kıyasla
    # Her bülten maçı için bir 1/2 ve 2/1 skor olasılığı üret
    results_12 = []
    results_21 = []

    for bm in bulten_matches:
        odds = bm.get("odds", {})
        ms1 = odds.get("1", [None])[0]
        ms2 = odds.get("2", [None])[0]
        
        if not ms1 or not ms2:
            continue
            
        try:
            ms1_val = float(ms1)
            ms2_val = float(ms2)
        except ValueError:
            continue

        # Örnek skor hesaplama: MS 1 ve MS 2 oranlarının 1/2 ve 2/1 geçmiş ortalamalarına yakınlığı
        # 1/2 için genelde MS 2 oranı düşük, MS 1 oranı yüksek olur (deplasman favori iken ev öne geçmiştir veya tersi)
        # Şimdilik bültendeki tüm maçlar için temel bir eşleşme puanı ve geçmiş benzerlik oranı üretiyoruz.
        
        # Geçmiş 1/2 oranlarının ortalama MS 1 ve MS 2 değerleri
        avg_12_ms1 = sum(float(o["1"][0]) for o in history_12 if "1" in o and o["1"][0]) / max(1, len([o for o in history_12 if "1" in o and o["1"][0]]))
        avg_12_ms2 = sum(float(o["2"][0]) for o in history_12 if "2" in o and o["2"][0]) / max(1, len([o for o in history_12 if "2" in o and o["2"][0]]))
        
        # Basit yakınlık skoru (0 ile 100 arası)
        diff_12 = abs(ms1_val - avg_12_ms1) + abs(ms2_val - avg_12_ms2)
        score_12 = max(0, 100 - (diff_12 * 10))

        results_12.append({
            "ts": bm.get("ts"),
            "lg": bm.get("lg"),
            "h": bm.get("h"),
            "a": bm.get("a"),
            "odds": odds,
            "score": round(score_12, 1),
            "match": f"{bm.get('h')} - {bm.get('a')}"
        })

        # 2/1 için
        avg_21_ms1 = sum(float(o["1"][0]) for o in history_21 if "1" in o and o["1"][0]) / max(1, len([o for o in history_21 if "1" in o and o["1"][0]]))
        avg_21_ms2 = sum(float(o["2"][0]) for o in history_21 if "2" in o and o["2"][0]) / max(1, len([o for o in history_21 if "2" in o and o["2"][0]]))
        
        diff_21 = abs(ms1_val - avg_21_ms1) + abs(ms2_val - avg_21_ms2)
        score_21 = max(0, 100 - (diff_21 * 10))

        results_21.append({
            "ts": bm.get("ts"),
            "lg": bm.get("lg"),
            "h": bm.get("h"),
            "a": bm.get("a"),
            "odds": odds,
            "score": round(score_21, 1),
            "match": f"{bm.get('h')} - {bm.get('a')}"
        })

    # Skorlarına göre sırala
    results_12.sort(key=lambda x: -x["score"])
    results_21.sort(key=lambda x: -x["score"])

    out_data = {
        "updated": int(time.time()),
        "iyms_12": results_12[:50], # En yüksek 50 maç
        "iyms_21": results_21[:50]
    }

    os.makedirs(DOCS_DATA, exist_ok=True)
    out_path = os.path.join(DOCS_DATA, "iyms_bulten.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out_data, f, ensure_ascii=False, indent=2)
    
    print(f"IY/MS bülten analizi kaydedildi: {out_path} ({len(results_12)} maç)")


if __name__ == "__main__":
    main()
