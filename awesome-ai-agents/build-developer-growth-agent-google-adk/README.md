# Developer Growth Agent

Bu proje, GitHub repolarını analiz eden ve buna göre GitHub + LeetCode + LinkedIn odaklı somut bir gelişim planı üreten multi-agent bir uygulamadır. LeetCode tarafı scrape yerine manuel problem işaretleme ile çalışır. Tüm öneriler hedef kariyere göre özelleştirilebilir.

## Ne Yapıyor

Sistem 7 ajanla çalışır:

1. `Profile Onboarding`
- `.env` içindeki GitHub, LeetCode ve LinkedIn profillerini çözer
- İlk girişte hangi kaynakların tanımlı olduğunu belirler
- Raporun kapsamını netleştirir

2. `Repo Scout`
- GitHub reposunu listeler
- Envanter çıkarır
- Öne çıkan repolardan örnek kod parçaları alır

3. `Skill Profiler`
- Repo kanıtlarından yetenek profili çıkarır
- Güçlü tarafları ve eksikleri sınıflandırır
- Tahmin yaparken kesin konuşmaz, kanıt seviyesini belirtir

4. `LeetCode Coach`
- LeetCode soru menüsünü kullanır
- Çözülen soru id'lerine göre eksik topic'leri çıkarır
- Hedef role göre ödev listesi üretir

5. `LinkedIn Advisor`
- Recruiter gibi düşünür
- Hedef role başvururken profilin nasıl algılanacağını söyler
- Gönderi, görünürlük ve başvuru eksiklerini listeler

6. `GitHub Career Coach`
- GitHub profilini işe başvuru açısından okur
- Hedef role göre proje ve profil düzenleme önerir

7. `Growth Coach`
- GitHub kanıtını ana veri olarak kullanır
- LinkedIn, LeetCode ve GitHub önerilerini birleştirir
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
LEETCODE_USERNAME=your_leetcode_username
LEETCODE_PROFILE_URL=https://leetcode.com/u/your_leetcode_username/
LEETCODE_COMPLETED_IDS=1,20,121
LINKEDIN_PROFILE_URL=https://www.linkedin.com/in/your-linkedin-slug/
CAREER_TARGET=data analyst
MAX_REPOS=8
```

Notlar:
- `GITHUB_TOKEN` public repolar için zorunlu değil.
- Private repo analizi için token gerekir.
- `LEETCODE_COMPLETED_IDS` solved question id listesidir. Virgülle ayrılır.
- `CAREER_TARGET` örnek: `data analyst`, `backend developer`, `data scientist`.
- `LEETCODE_USERNAME`, `LEETCODE_PROFILE_URL` ve `LINKEDIN_PROFILE_URL` tanımlıysa uygulama ilk açılışta bunları roadmap'e dahil eder.
- Mevcut sürümde canlı veri çekilen tek kaynak GitHub'dır.
- LeetCode solved id listesi ve `CAREER_TARGET` birlikte öneri motorunu besler.
- LinkedIn değerleri ve kariyer hedefi recruiter tarzı öneriler üretmek için kullanılır.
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
- `LEETCODE_USERNAME`, `LEETCODE_PROFILE_URL` ve `LINKEDIN_PROFILE_URL` varsa rapora otomatik eklenir
- `LEETCODE_COMPLETED_IDS` varsa LeetCode önerileri buna göre şekillenir
- `CAREER_TARGET` varsa tüm öneriler hedef role göre özelleşir
- İstersen bu profil değerlerini, solved id listesini ve hedef role bilgisini mesajda ayrıca override edebilirsin

## Çıktı

Final çıktı şu başlıkları içerir:
- Career target summary
- LinkedIn recruiter review
- LeetCode homework for the target role
- GitHub portfolio strategy
- Priority skill gaps
- 7-day action plan
- 30-day action plan

LeetCode track içinde:
- tamamlanan soru sayısı
- topic coverage
- sıradaki önerilen soru id'leri
- manuel menü mantığı

## Sorun Giderme

- 404 alırsan kullanıcı adını kontrol et
- `GITHUB_USERNAME` yanlışsa çıktı da yanlış olur
- `ollama serve` yerine çoğu durumda Ollama uygulamasının açık olması yeterli olur
- Eski oturum eski kullanıcı adını tutuyorsa yeni session aç
