# Həftə 1 hesabatı
Ad, soyad: [ADINI YAZ]  |  ID: 2026201204  |  Qrup: M656a

## Data
Generatoru 2026201204 ID-si ilə işə saldım. Fayl 934 476 data sətrindən
(başlıqla 934 477 sətir) ibarətdir və ölçüsü 38,33 MB-dır.

## (a) Ən səmərəli format
Mənim datamda ən səmərəli format Parquet zstd oldu. Ölçüsü 4,43 MB-dır:
CSV-dən (38,33 MB) 8,7 dəfə, JSON Lines-dan (82,44 MB) 18,6 dəfə kiçikdir.
Parquet snappy 7,18 MB idi, yəni zstd 38% daha kiçik oldu, oxuma vaxtı isə
eyni qaldı (tam oxuma 0,19 s, yazma 0,57 s-ə qarşı 0,59 s). Yalnız amount
sütununu oxumaq Parquet-də 0,01 s, JSON Lines-da isə 3,67 s çəkdi.
JSON Lines CSV-dən 2,15 dəfə böyükdür: sətir başına CSV-də təxminən 43,
JSON-da təxminən 92 bayt düşür, çünki JSON-da hər sətirdə sütun adları,
dırnaqlar və mötərizələr təkrarlanır. Parquet-də sətir başına cəmi
təxminən 5 bayt düşür, çünki dəyərlər sütun-sütun saxlanılır, category
(6 dəyər) və store (4 dəyər) lüğət kodlaşdırması ilə sıxılır, ədədlər isə
ikili formatda yazılır. JSON-da amount sütununu ayrıca oxumaq mümkün deyil,
bütün sətirləri oxumaq lazımdır (3,67 s tam oxuma 3,63 s ilə eynidir).

## (b) Vergüllü store dəyəri
Faylın 2-ci sətri belədir: `1,idman,"Bakı, Nərimanov",5.31,2026-05-21`.
Vergüllü dəyər dırnaq içinə alınıb. Python-un csv modulu dırnaq içindəki
vergülü sahə ayırıcısı saymır və "Bakı, Nərimanov"-u bir sahə kimi oxuyur,
ona görə sütunlar sürüşmür (sətir həmişə 5 sahə verir).

## (c) Ədədə çevrilməyən sətirlər
934 476 sətirdən 2 811-də (0,30%) amount vergüllə yazılmışdı (məsələn
12,5), buna görə float() ValueError verdi. Səbəb onluq ayırıcının nöqtə
yox, vergül olmasıdır. Bu sətirləri atmadım, vergülü nöqtəyə çevirib
topladım. Onların cəmi 89 711,37-dir, ümumi cəm isə 30 989 466,84.
Atsaydım ümumi cəm təxminən 0,29% azalardı və bəzi (kateqoriya, mağaza)
qruplarının nəticəsi səhv çıxardı.

## Üç üsulun müqayisəsi
| Üsul | Müddət | Yaddaş |
|---|---|---|
| Generator (sətir-sətir) | 2,11 s | 0,07 MB (tracemalloc) |
| pandas chunksize | 1,39 s | ≈ 54,7 MB (psutil) |
| DuckDB | 0,29 s | ≈ 48,3 MB (psutil) |

Üç üsul da eyni 24 qrupu verdi. Ən böyük fərq 0,000000017 oldu. Bu xəta
deyil: float ədədlər fərqli sırada toplananda son rəqəmlər bir az
fərqlənir (generator ardıcıl, pandas 100 000-lik hissələrlə, DuckDB
paralel toplayır). Vergüllü sətirlər səhv emal olunsaydı, fərq minlərlə
vahid olardı. DuckDB generatordan 7,3 dəfə, pandas-dan 4,8 dəfə sürətlidir.
Generator ən yavaşdır, amma yaddaşı demək olar ki, işlətmir. Yaddaşı iki
fərqli alətlə (tracemalloc və psutil) ölçdüm, ona görə müqayisə təxminidir.

