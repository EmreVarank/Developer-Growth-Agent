# Developer Growth Agent

Bu proje, GitHub repolarını analiz eden ve buna göre somut bir gelişim planı üreten multi-agent bir uygulamadır.

## Ne Yapıyor

Sistem 3 ajanla çalışır:

1. `Repo Scout`
- GitHub reposunu listeler
- Envanter çıkarır
- Öne çıkan repolardan örnek kod parçaları alır

2. `Skill Profiler`
- Repo kanıtlarından yetenek profili çıkarır
- Güçlü tarafları ve eksikleri sınıflandırır
- Tahmin yaparken kesin konuşmaz, kanıt seviyesini belirtir

3. `Growth Coach`
- Kanıta dayalı gelişim planı hazırlar
- Yeni proje önerileri üretir
- 7 günlük ve 30 günlük aksiyon listesi çıkarır

## Gelecek Yol Haritası

Bu proje daha sonra 3 ana modüle genişletilebilir:

1. GitHub analiz ajanı
- Repo yapısını, teknoloji yığınını ve çalışma alışkanlıklarını inceler
- Mevcut modül zaten bunun temelini oluşturuyor

2. LeetCode / HackerRank gelişim ajanı
- Eksik görülen konulara göre soru ve çalışma planı üretir
- Zorluk seviyesini ve tekrar sıklığını ayarlar

3. LinkedIn uzman ajanı
- Profil, özet ve deneyim bölümünü iyileştirme önerileri verir
- Networking ve görünürlük tarafında tavsiye üretir

Önerilen sıra bu şekildedir:
- Önce GitHub
- Sonra LeetCode / HackerRank
- En son LinkedIn

Sebep:
- GitHub en gerçek veri kaynağıdır
- Kod problemleri ölçülebilir gelişim sağlar
- LinkedIn tarafı veri erişimi ve güvenilirlik açısından daha hassastır

## Kurulum

Windows PowerShell:

```powershell
cd <repo-root>\awesome-ai-agents\build-developer-growth-agent-google-adk
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --no-cache-dir -r requirements.txt
```

## Ortam Değişkenleri

`.env.example` dosyasını `.env` olarak kopyala.

```env
LLM_MODEL=llama3.1
LLM_API_BASE=http://localhost:11434/v1
GITHUB_USERNAME=your_github_username
GITHUB_TOKEN=
MAX_REPOS=8
```

Notlar:
- `GITHUB_TOKEN` public repolar için zorunlu değil.
- Private repo analizi için token gerekir.
- `GITHUB_USERNAME` yanlış kalırsa yeni oturum aç.
- `LLM_PROVIDER` bu projede kullanılmıyor. Yerel OpenAI-uyumlu endpoint üzerinden çalışıyor.

## Çalıştırma

Ollama tarafında model hazır olsun:

```powershell
ollama pull llama3.1
```

ADK web arayüzünü başlat:

```powershell
adk web
```

Windows'ta `8000` portu doluysa:

```powershell
adk web --port 8001
```

## Kullanım

- Web arayüzünde yeni oturum aç
- Eğer `.env` içinde `GITHUB_USERNAME` tanımlıysa doğrudan analiz başlar
- İstersen kullanıcı adını mesajda ayrıca verebilirsin

## Çıktı

Final çıktı şu başlıkları içerir:
- Repo özeti
- Skill profile
- Güçlü taraflar
- Eksikler
- Next project ideas
- 7-day to-do list
- 30-day growth plan

## Sorun Giderme

- 404 alırsan kullanıcı adını kontrol et
- `GITHUB_USERNAME` yanlışsa çıktı da yanlış olur
- `ollama serve` yerine çoğu durumda Ollama uygulamasının açık olması yeterli olur
- Eski oturum eski kullanıcı adını tutuyorsa yeni session aç
