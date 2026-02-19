# Devonnic System Sentinel

Canlı sistem metrikleri ve ağ telemetrisi sunan, terminal tabanlı bir izleme aracı.

## Özellikler

- CPU / RAM / Disk kullanımını anlık gösterim
- İndirme / yükleme hızları ve toplam ağ trafiği takibi
- Canlı güvenlik log akışı simülasyonu
- `rich` ile modern terminal dashboard arayüzü

## Kurulum

```bash
python -m pip install -r requirements.txt
```

## Kullanım

```bash
python app.py
```

## Proje Yapısı

- `app.py` – giriş noktası
- `devonnic_sentinel/main.py` – dashboard ve izleme mantığı

## Lisans

Bu proje [MIT License](LICENSE) ile lisanslanmıştır.
