# Process vs Thread Demo Lab

Python ile **single-thread, multi-thread ve multi-process** yürütme modellerinin aynı CPU ağırlıklı görev üzerindeki performansını karşılaştıran uygulamalı bir işletim sistemleri laboratuvarı.

> **Temel bulgu:** Beşer tekrarlı ölçümlerde multi-process en kısa medyan çalışma süresini verdi: **0.7942 saniye**. Single-thread'e göre yaklaşık **1.93 kat hızlanma** gözlemlendi. Bu sonuç, CPU-bound saf Python kodunun ayrı process'lerde paralel çalışabilmesiyle uyumludur; bütün iş yükleri için garanti değildir.

## İçindekiler

1. [Projenin amacı](#1-projenin-amacı)
2. [Teorik arka plan](#2-teorik-arka-plan)
3. [Deney tasarımı](#3-deney-tasarımı)
4. [Dosya yapısı ve çalıştırma](#4-dosya-yapısı-ve-çalıştırma)
5. [Gerçek benchmark ölçümleri](#5-gerçek-benchmark-ölçümleri)
6. [Performans analizi](#6-performans-analizi)
7. [Sınırlılıklar](#7-sınırlılıklar)
8. [Sonuç ve kazanımlar](#8-sonuç-ve-kazanımlar)
9. [Kaynaklar](#9-kaynaklar)

## 1. Projenin amacı

Bu laboratuvarda aynı hesaplama işini üç farklı şekilde çalıştırdım:

1. **Single-thread:** Görevleri tek bir process'in ana thread'inde sırayla yürütmek.
2. **Multi-thread:** Görevleri aynı process içerisindeki dört worker thread'e dağıtmak.
3. **Multi-process:** Görevleri ayrı bellek alanlarına sahip dört worker process'e dağıtmak.

Yanıt aradığım sorular:

- Process ile thread arasındaki fark nedir?
- Çok sayıda thread kullanmak CPU-bound işlemlerin otomatik olarak hızlanmasını sağlar mı?
- CPython'daki Global Interpreter Lock (GIL) hangi sonuçları etkiler?
- OS scheduling ve process/thread oluşturma maliyetleri performans ölçümlerini nasıl değiştirir?

**Hipotez:** Standart CPython 3.12 altında saf Python ile yazılmış CPU-bound bir görevde multi-thread belirgin bir hızlanma sağlamayabilir. Multi-process, ayrı Python yorumlayıcılarıyla birden fazla CPU çekirdeğini kullanabildiğinden yeterince büyük görevlerde avantaj sağlayabilir.

## 2. Teorik arka plan

### 2.1. Process nedir?

**Process (süreç)**, çalışmakta olan bir programın işletim sistemi tarafından yönetilen örneğidir. Her process'in kendi **sanal adres alanı** ve işletim sistemi tarafından yönetilen kaynakları vardır. Normal koşullarda başka bir process'in belleğine doğrudan erişemez; veri paylaşımı için IPC (inter-process communication), pipe, queue veya paylaşımlı bellek gibi mekanizmalar kullanılır.

Bir process en az bir thread içerir. Bu laboratuvarda oluşturulan worker process'ler ayrı Python yorumlayıcıları ile çalışır.

### 2.2. Thread nedir?

**Thread (iş parçacığı)**, bir process içerisindeki yürütme birimidir. Aynı process'in thread'leri kod, heap ve diğer birçok kaynağı paylaşır; her thread'in ise kendi yürütme durumu ve stack'i vardır.

Paylaşılan bellek sayesinde iletişim kolaylaşabilir; fakat aynı veriye eşzamanlı yazma durumunda **race condition** gibi sorunlar doğabilir. Bu durumlarda lock gibi senkronizasyon mekanizmaları kullanılabilir.

| Özellik             | Process                            | Thread                                 |
| ------------------- | ---------------------------------- | -------------------------------------- |
| Bellek              | Ayrı sanal adres alanı             | Aynı process'in adres alanını paylaşır |
| Oluşturma maliyeti  | Genellikle daha yüksek             | Genellikle daha düşük                  |
| Veri paylaşımı      | IPC veya paylaşımlı bellek gerekir | Ortak nesnelere erişim mümkündür       |
| Hata izolasyonu     | Genellikle daha güçlü              | Aynı process'i etkileyebilir           |
| Bu labdaki kullanım | `ProcessPoolExecutor`              | `ThreadPoolExecutor`                   |

### 2.3. Concurrency ve parallelism

- **Concurrency (eşzamanlılık):** Birden fazla işin yürütülmesinin zaman bakımından iç içe geçmesidir. İşler mutlaka aynı fiziksel anda çalışmaz.
- **Parallelism (paralellik):** Farklı işlerin gerçekten aynı anda, örneğin farklı CPU çekirdeklerinde yürütülmesidir.

**OS scheduler (işletim sistemi zamanlayıcısı)** çalışmaya hazır thread'lerin hangi CPU'da, ne zaman çalışacağını belirler. Thread'ler arasında geçiş yapmak (_context switch_) da belli bir ek maliyet oluşturabilir.

### 2.4. CPU-bound ve I/O-bound

**CPU-bound:** Programın süresi esas olarak hesaplama kapasitesine bağlıdır. Bu labdaki sayıların karelerini toplama işi buna örnektir.

**I/O-bound:** İşin önemli kısmı ağ, dosya, veritabanı gibi dış kaynakları beklemeyle geçer. Bu tür işlerde bir thread beklerken diğer thread çalışabildiği için multithreading verimli olabilir.

### 2.5. Python'da GIL neden önemli?

Standart **CPython 3.12** yorumlayıcısında **Global Interpreter Lock (GIL)**, aynı process içindeki thread'lerin Python bytecode'unu aynı anda çalıştırmasını kısıtlar.

Bu nedenle:

- Saf Python ile yapılan **CPU-bound** hesaplamalarda dört thread oluşturmak otomatik olarak dört çekirdekte aynı anda hesaplama yapılması anlamına gelmez.
- **I/O-bound** görevlerde veya GIL'i serbest bırakan bazı yerel kütüphanelerde thread'ler yararlı olabilir.
- Ayrı process'lerin kendi yorumlayıcıları ve GIL'leri bulunduğundan **multi-process**, saf Python CPU-bound işler için birden fazla çekirdekten yararlanabilir.

> Not: Python'un farklı uygulamaları ve daha yeni CPython sürümlerindeki isteğe bağlı free-threaded yapılar farklı davranabilir. Bu yorum, deneyde kullanılan standart CPython 3.12 modeli içindir.

## 3. Deney tasarımı

### 3.1. Bütün yöntemlerde aynı hesaplama

Her dosyada aynı fonksiyon mantığı kullanıldı:

```python
def cpu_task(iterations):
    total = 0
    for i in range(iterations):
        total += i * i
    return total
```

**Sabitler:**

```python
TASK_COUNT = 4
ITERATIONS_PER_TASK = 5_000_000
```

Toplamda dört görev, her biri beş milyon yineleme yaparak sayıların karelerini topladı. Her koşulda aynı hesaplama yapılabilmesi için fonksiyonun, görev sayısının ve görev başına iterasyon sayısının aynı tutulmasına dikkat edildi.

### 3.2. Üç yürütme modeli

| Dosya              | Yöntem        | Görevleri çalıştırma şekli                                      |
| ------------------ | ------------- | --------------------------------------------------------------- |
| `single_thread.py` | Single-thread | Dört kez sırayla `cpu_task(...)` çağrısı                        |
| `multi_thread.py`  | Multi-thread  | `ThreadPoolExecutor(max_workers=4)` ile görev dağıtımı          |
| `multi_process.py` | Multi-process | `ProcessPoolExecutor(max_workers=4)` ile ayrı süreçlere dağıtım |

Her dosya `time.perf_counter()` ile işlerin tamamlanmasına kadar geçen **duvar saati süresini (wall-clock time)** ölçtü. Multi-process ölçümünde worker process'lerin oluşturulması ve görev sonuçlarının ana process'e aktarılması da süreye dahildir.

### 3.3. Doğruluk kontrolü: Checksum

Üç yöntem için de hesaplama sonuçları toplanıp aşağıdaki checksum elde edildi:

```text
166666616666670000000
```

**Checksum eşitliği kritik önemdedir.** Önceki geliştirme denemesinde `total += i * i` yerine yanlışlıkla `total *= i * i` yazılması sonuçları `0` yapmıştı. Bu nedenle hatalı denemenin süresi performans karşılaştırmasına dahil edilmedi. Doğru işlemi yapan üç sürümün checksum'ları eşit olduğunda ölçümler karşılaştırıldı.

### 3.4. Windows için `__main__` koruması

Windows'ta yeni worker process başlatılırken ana Python modülü yeniden içe aktarılabilir. Bu nedenle özellikle `multi_process.py` içinde process başlatan bölümün şu yapının altında olması önemlidir:

```python
if __name__ == "__main__":
    # Programın ölçüm ve process oluşturma kodu
    ...
```

`cpu_task` fonksiyonu ise worker process'lerin erişebilmesi için modülün üst seviyesinde tanımlıdır.

### 3.5. Ölçüm tekrarı

Her yöntem **beş kez ayrı program çalıştırması** olarak test edildi. Sonuçların ortalaması yerine **medyanı** kullanıldı; böylece uç ölçümlerin temsilî değere etkisi azaltıldı.

## 4. Dosya yapısı ve çalıştırma

```text
03-process-vs-thread/
├── single_thread.py
├── multi_thread.py
├── multi_process.py
└── README.md
```

**Gereksinim:** Python 3.x. Bu deneyde kullanılan `time` ve `concurrent.futures` standart Python kütüphanesindedir; ek paket kurulumu gerekmez.

Windows / Git Bash terminalinde ilgili klasörde:

```bash
py single_thread.py
py multi_thread.py
py multi_process.py
```

Beşer tekrar almak için:

```bash
for i in {1..5}; do py single_thread.py; done
for i in {1..5}; do py multi_thread.py; done
for i in {1..5}; do py multi_process.py; done
```

**Test ortamı:** Windows, Git Bash terminali, Intel Core i7-10750H işlemci (6 fiziksel çekirdek, 12 mantıksal işlemci); Python 3.12 kurulumundan çalıştırıldı. Sıcaklık, güç modu ve arka plan yükü ayrıca sabitlenmedi.

## 5. Gerçek benchmark ölçümleri

Beş tekrarın tamamında bütün yöntemler aynı checksum değerini verdi. Süreler saniye cinsindendir.

|     Deneme | Single-thread (s) | Multi-thread (s) | Multi-process (s) |
| ---------: | ----------------: | ---------------: | ----------------: |
|          1 |            1.3186 |           1.6105 |            0.8168 |
|          2 |            1.5321 |           1.5649 |            0.7569 |
|          3 |            1.7657 |           1.3564 |            0.9050 |
|          4 |            1.5446 |           1.4406 |            0.7486 |
|          5 |            1.3434 |           1.3046 |            0.7942 |
| **Medyan** |        **1.5321** |       **1.4406** |        **0.7942** |

**Checksum (üç yöntemin her tekrarında):** `166666616666670000000`

### Medyanlara göre karşılaştırma

| Karşılaştırma                                          |               Sonuç |
| ------------------------------------------------------ | ------------------: |
| Multi-process / Single-thread hızlanma                 |           **1.93×** |
| Multi-process'in single-thread'e göre süre azalması    |          **%48.16** |
| Multi-thread'in single-thread'e göre medyan süre farkı | **%5.97 daha kısa** |

Hızlanma hesabı:

```text
speedup = single_thread_median / multi_process_median
        = 1.5321 / 0.7942
        ≈ 1.93x
```

Bu sonuçlar **tek bir bilgisayarda, tek bir görev tipi için** elde edilmiştir. Diğer işlerde aynı oranları beklemek doğru değildir.

## 6. Performans analizi

### Single-thread

Dört görev arka arkaya çalıştırıldı. Başka bir görevle CPU hesaplaması paylaşılmadığı için temel karşılaştırma noktasıdır. Medyan süre **1.5321 saniye** oldu.

### Multi-thread

Dört worker thread aynı process içerisinde çalıştı. Medyan süre **1.4406 saniye** oldu. Bu sonuç single-thread medyanından yaklaşık %5.97 kısadır; ancak **GIL'in ortadan kalktığı veya dört saf Python hesaplamasının paralel yürütüldüğü anlamına gelmez**. İşletim sistemi zamanlaması, CPU frekansı, arka plan yükü ve ölçüm değişkenliği bu küçük farkı açıklayabilir. Tekrarlarda bazı multi-thread ölçümleri single-thread'den de uzun sürdü.

### Multi-process

Dört görev ayrı Python process'lerine dağıtıldı. Medyan süre **0.7942 saniye** oldu. Bu, single-thread'e göre yaklaşık **1.93× hızlanma** anlamına gelir. Ayrı process'lerde gerçek paralel CPU yürütmesi, bu hızlanmayı açıklayan önemli bir etkendir.

### Neden tam 4× hızlanma yok?

- Worker process oluşturmak ve yönetmek zaman alır.
- Görev girişleri ile sonuçlar süreçler arasında aktarılır; serileştirme/iletişim maliyeti vardır.
- CPU çekirdekleri başka uygulamalarla paylaşılır.
- İşlemci frekansı, ısı ve güç kısıtlamaları değişebilir.
- İşlerin dağıtımı ve sonuçların toplanması ek süre gerektirir.

**Sonuç:** Multi-process bu CPU-bound örnekte daha hızlıdır. Fakat I/O-bound bir işte thread kullanımı daha uygun ve ekonomik olabilir.

## 7. Sınırlılıklar

1. **Ölçüm adedi sınırlı:** Her yöntem beş kez çalıştırıldı; bu, kapsamlı istatistiksel analiz için yeterli olmayabilir.
2. **Sabit çalıştırma sırası:** Beş single-thread çalıştırmasından sonra beş multi-thread, ardından beş multi-process çalıştırıldı. Sıra etkisi olabilir.
3. **Çalıştırma koşulları sabit değil:** İşletim sistemi arka plan görevleri, CPU frekansı, güç yönetimi ve ısı etkileri kontrol edilmedi.
4. **Süre yalnızca bu iş yükünü anlatıyor:** Matematiksel hesaplama için elde edilen performans farkını disk, ağ veya veritabanı işlemlerine genellemek doğru değildir.
5. **Process overhead dahil:** Multi-process süresinde işçi process'lerin başlatılması ve sonuçların aktarılması da vardır. Çok kısa işler için bu maliyet avantajı ortadan kaldırabilir.
6. **CPU kullanımı doğrudan örneklenmedi:** İşletim sisteminin hangi thread'i hangi çekirdeğe yerleştirdiği ve gerçek çekirdek kullanımı ölçülmedi. Paralellik yorumu yürütme modeli ve sürelerle uyumludur, doğrudan çekirdek izleme verisi değildir.
7. **Standart CPython varsayımı:** GIL yorumları standart CPython 3.12 yürütme modeli içindir; farklı Python uygulamaları veya GIL'siz yapılandırmalar farklı sonuçlar verebilir.

### İleri çalışma fikirleri

- Çalıştırma sırasını rastgeleleştirerek ve tekrar sayısını artırarak medyan ile dağılımları incelemek.
- `TASK_COUNT=1, 2, 4, 6` değerlerinde ölçeklenme grafiği oluşturmak.
- CPU-bound deneyine ek olarak dosya/ağ beklemeli bir **I/O-bound** deney yapmak.
- Farklı büyüklükte görevler deneyerek multi-process başlatma maliyetinin hangi noktada avantajı bastırdığını araştırmak.
- OS düzeyinde CPU kullanımını ve worker PID'lerini izlemek.

## 8. Sonuç ve kazanımlar

Bu labda process/thread ayrımını, paylaşılan ve ayrı sanal adres alanlarını, concurrency/paralellik farkını, CPU-bound ve I/O-bound iş türlerini, GIL'i, OS scheduling kavramını ve Python'da `ThreadPoolExecutor`/`ProcessPoolExecutor` kullanımını uygulamalı olarak öğrendim.

En önemli teknik çıkarım: **Thread sayısını artırmak CPU-bound saf Python kodunu otomatik olarak paralelleştirmez.** Bu deneyde multi-process en kısa medyan süreyi verdi ve single-thread'e göre yaklaşık **1.93 kat** daha hızlı tamamlandı. Bu farkın değerlendirilmesinde process oluşturma ve iletişim maliyetleri ile değişken sistem koşulları da dikkate alınmalıdır.

## 9. Kaynaklar

- [Python 3.12 — `threading` ve GIL](https://docs.python.org/3.12/library/threading.html)
- [Python 3.12 — `concurrent.futures`](https://docs.python.org/3.12/library/concurrent.futures.html)
- [Python 3.12 — `multiprocessing` ve Windows'ta güvenli başlatma](https://docs.python.org/3.12/library/multiprocessing.html)
- [Python 3.12 — `time.perf_counter()`](https://docs.python.org/3.12/library/time.html#time.perf_counter)
