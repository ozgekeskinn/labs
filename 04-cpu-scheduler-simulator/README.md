# CPU Scheduler Simulator

**CPU Scheduler Simulator**, işletim sistemlerinde kullanılan CPU zamanlama algoritmalarını Python ile simüle eden bir konsol uygulamasıdır. Kullanıcıdan alınan process bilgileriyle **FCFS (First Come, First Served)**, **SJF (Shortest Job First)** ve **Round Robin** algoritmaları çalıştırılır. Her process için tamamlanma zamanı (CT), sistemde kalma süresi (TAT) ve bekleme süresi (WT) hesaplanır; algoritmaların ortalama sonuçları karşılaştırılır.

## İçindekiler

- [Projenin Amacı](#projenin-amacı)
- [Kullanılan Teknolojiler ve Kavramlar](#kullanılan-teknolojiler-ve-kavramlar)
- [Algoritmalar](#algoritmalar)
- [Zamanlama Metrikleri](#zamanlama-metrikleri)
- [Proje Yapısı](#proje-yapısı)
- [Kurulum ve Çalıştırma](#kurulum-ve-çalıştırma)
- [Örnek Kullanım](#örnek-kullanım)
- [Algoritmaların Karşılaştırılması](#algoritmaların-karşılaştırılması)
- [Giriş Doğrulama](#giriş-doğrulama)
- [Öğrenilen Konular](#öğrenilen-konular)

## Projenin Amacı

Bu laboratuvar çalışmasının amacı, bir işletim sisteminin CPU'yu hazır durumdaki process'ler arasında hangi kurallarla paylaştırdığını uygulamalı olarak incelemektir.

Program, her process için şu bilgileri kullanıcıdan alır:

| Alan                  | Açıklama                                     |
| --------------------- | -------------------------------------------- |
| **Process ID (PID)**  | Process'in benzersiz kimliği                 |
| **Arrival Time (AT)** | Process'in sisteme geliş zamanı              |
| **Burst Time (BT)**   | Process'in ihtiyaç duyduğu toplam CPU süresi |

Aynı process listesi üç farklı zamanlama algoritmasıyla işlenerek sonuçların nasıl değiştiği gözlemlenir.

> **Kapsam:** Uygulama gerçek işletim sistemi process'lerini başlatmaz veya CPU'yu yönetmez. Tek CPU üzerinde zamanın ilerleyişini **simüle eder**. I/O beklemeleri ve context switch için ek zaman maliyeti modellenmez.

## Kullanılan Teknolojiler ve Kavramlar

- **Python 3** — Uygulama ve algoritmaların geliştirilmesi.
- **CPU Scheduling** — Sıradaki CPU çalışmasının hangi process'e verileceğinin belirlenmesi.
- **Process** — İşletim sistemi tarafından çalıştırılan program örneği.
- **Ready Queue** — CPU'da çalışmayı bekleyen hazır process'lerin kuyruğu.
- **Queue / FIFO** — Kuyruğa önce giren öğenin önce çıkarılması yaklaşımı.
- **`collections.deque`** — Round Robin'de hazır kuyruğunu yönetmek için kullanılan veri yapısı.
- **Preemptive / Non-preemptive** — Çalışan bir process'in kesilerek CPU'nun başka bir process'e verilip verilemeyeceği.

## Algoritmalar

### 1. FCFS (First Come, First Served)

**FCFS**, process'leri geliş zamanlarına göre sıralayan **non-preemptive (kesmesiz)** bir algoritmadır.

- Önce gelen process önce çalıştırılır.
- CPU'yu alan process, Burst Time süresi tamamlanana kadar çalışmaya devam eder.
- Bu uygulamada geliş zamanları eşitse kullanıcının giriş sırası korunur.
- Uzun süren bir process, arkasındaki kısa process'lerin beklemesine neden olabilir (**convoy effect**).

### 2. SJF (Shortest Job First)

Bu projede **non-preemptive SJF** uygulanmıştır.

- CPU yeni bir process seçeceğinde yalnızca **o ana kadar gelmiş** process'leri değerlendirir.
- Hazır process'ler arasından **Burst Time değeri en küçük** olan seçilir.
- Process çalışmaya başladıktan sonra tamamlanıncaya kadar kesilmez.
- Bazı senaryolarda ortalama bekleme süresini düşürür; kısa işlerin sürekli gelmesi uzun işlerin gecikmesine (**starvation**) yol açabilir.

> SJF, gelecekte gelecek process'leri önceden seçmez. Örneğin kısa bir process henüz gelmemişse CPU, o anda hazır olan process'lerden birini çalıştırır.

### 3. Round Robin (RR)

**Round Robin**, process'lere sırayla CPU zamanı veren **preemptive (kesmeli)** bir algoritmadır.

- Kullanıcı bir **Time Quantum** değeri belirler.
- Her process tek seferde en fazla quantum kadar CPU kullanır.
- Süresi biten process tamamlanır; işi kalan process hazır kuyruğunun sonuna eklenir.
- Hazır kuyruğunda başka process yoksa aynı process yeniden çalışabilir.
- Kuyruk yapısı için Python'un **`deque`** veri yapısı kullanılır.

**Time Quantum** küçüldükçe CPU paylaşımı daha sık gerçekleşebilir. Gerçek sistemlerde bunun daha fazla context switch maliyeti oluşturabileceği unutulmamalıdır; bu simülatör söz konusu maliyeti hesaplamaz.

## Zamanlama Metrikleri

| Kısaltma | İngilizce adı   | Açıklama                                                      |
| -------- | --------------- | ------------------------------------------------------------- |
| **AT**   | Arrival Time    | Process'in geliş zamanı                                       |
| **BT**   | Burst Time      | Process'in ihtiyaç duyduğu toplam CPU süresi                  |
| **CT**   | Completion Time | Process'in tamamlandığı zaman                                 |
| **TAT**  | Turnaround Time | Process'in sisteme gelişinden tamamlanmasına kadar geçen süre |
| **WT**   | Waiting Time    | Process'in CPU bekleyerek geçirdiği toplam süre               |

Hesaplamalar:

```text
TAT = CT - AT
WT  = TAT - BT

Average Waiting Time    = Toplam WT  / Process Sayısı
Average Turnaround Time = Toplam TAT / Process Sayısı
```

Örneğin `AT = 1`, `BT = 3`, `CT = 8` ise:

```text
TAT = 8 - 1 = 7
WT  = 7 - 3 = 4
```

Bu simülasyonda I/O beklemeleri bulunmadığı için `WT = TAT - BT` bağıntısı kullanılır.

## Proje Yapısı

```text
04-cpu-scheduler-simulator/
├── scheduler.py
├── algorithms/
│   ├── fcfs.py
│   ├── sjf.py
│   └── round_robin.py
└── README.md
```

| Dosya                       | Görevi                                                                                        |
| --------------------------- | --------------------------------------------------------------------------------------------- |
| `scheduler.py`              | Process bilgilerini alır, girişleri doğrular, algoritmaları çalıştırır ve sonuçları yazdırır. |
| `algorithms/fcfs.py`        | FCFS algoritmasını uygular.                                                                   |
| `algorithms/sjf.py`         | Non-preemptive SJF algoritmasını uygular.                                                     |
| `algorithms/round_robin.py` | Time Quantum ve hazır kuyruk kullanarak Round Robin algoritmasını uygular.                    |
| `README.md`                 | Projenin açıklamasını, kullanımını ve örnek sonuçlarını içerir.                               |

## Kurulum ve Çalıştırma

**Gereksinim:** Python 3. Ek bir üçüncü taraf pakete ihtiyaç yoktur.

Terminalde `04-cpu-scheduler-simulator` klasörüne geçerek programı çalıştırın:

**Windows (Python Launcher):**

```bash
py scheduler.py
```

**Linux / macOS:**

```bash
python3 scheduler.py
```

Programın istediği sırayla:

1. Process sayısını,
2. Her process için ID, Arrival Time ve Burst Time değerlerini,
3. Round Robin için Time Quantum değerini

girin. Uygulama FCFS, SJF ve Round Robin sonuçlarını ayrı ayrı görüntüler.

## Örnek Kullanım

Aşağıdaki process bilgileriyle program çalıştırılmıştır:

| Process | Arrival Time | Burst Time |
| ------- | -----------: | ---------: |
| P1      |            0 |          5 |
| P2      |            1 |          3 |
| P3      |            2 |          1 |

**Time Quantum:** `2`

### Terminal çıktısı

```text
===== FCFS RESULTS =====
P1 | CT: 5 | TAT: 5 | WT: 0
P2 | CT: 8 | TAT: 7 | WT: 4
P3 | CT: 9 | TAT: 7 | WT: 6

Average Waiting Time: 3.33
Average Turnaround Time: 6.33

===== SJF RESULTS =====
P1 | CT: 5 | TAT: 5 | WT: 0
P3 | CT: 6 | TAT: 4 | WT: 3
P2 | CT: 9 | TAT: 8 | WT: 5

Average Waiting Time: 2.67
Average Turnaround Time: 5.67

===== ROUND ROBIN RESULTS =====
P3 | CT: 5 | TAT: 3 | WT: 2
P2 | CT: 8 | TAT: 7 | WT: 4
P1 | CT: 9 | TAT: 9 | WT: 4

Average Waiting Time: 3.33
Average Turnaround Time: 6.33
```

### CPU zaman çizelgesi (Gantt gösterimi)

```text
FCFS:        0 -- P1 -- 5 -- P2 -- 8 -- P3 -- 9
SJF:         0 -- P1 -- 5 -- P3 -- 6 -- P2 -- 9
Round Robin: 0 - P1 - 2 - P2 - 4 - P3 - 5 - P1 - 7 - P2 - 8 - P1 - 9
```

## Algoritmaların Karşılaştırılması

Yukarıdaki örnek için:

| Algoritma             | Average Waiting Time | Average Turnaround Time |
| --------------------- | -------------------: | ----------------------: |
| FCFS                  |                 3.33 |                    6.33 |
| SJF                   |             **2.67** |                **5.67** |
| Round Robin (`q = 2`) |                 3.33 |                    6.33 |

Bu senaryoda en düşük ortalama bekleme ve tamamlanma süreleri **SJF** ile elde edilmiştir. Bununla birlikte, sonuçlar process'lerin geliş zamanlarına, CPU sürelerine ve Round Robin'de belirlenen quantum değerine bağlıdır. Tek bir senaryoya bakılarak bir algoritmanın her durumda daha iyi olduğu söylenemez.

## Giriş Doğrulama

Program hatalı girişlerde kullanıcıyı uyarır ve yeniden giriş ister:

- **Process sayısı:** En az `1`.
- **Process ID:** Boş olamaz, daha önce kullanılan bir ID tekrar girilemez.
- **Arrival Time:** `0` veya pozitif tam sayı.
- **Burst Time:** Pozitif tam sayı.
- **Time Quantum:** Pozitif tam sayı.
- **Sayısal girdiler:** Tam sayıya çevrilemeyen değerler reddedilir.

## Öğrenilen Konular

Bu lab ile FCFS, non-preemptive SJF ve Round Robin algoritmalarının çalışma mantığı; **process**, **ready queue**, **FIFO**, **preemption**, **Time Quantum** ve CPU'nun boşta kaldığı durumlar uygulamalı olarak incelenmiştir. Ayrıca **CT, TAT ve WT** değerlerinin hesaplanması ve farklı zamanlama algoritmalarının aynı process kümesi üzerinde karşılaştırılması pekiştirilmiştir.
