# T129 ATAK Faz-2 3D baskı maketi

T129 ATAK taarruz helikopterinin 1:72 ölçekli durağan sergi maketi. Resmî ürün değildir, hobi amaçlı çizilmiştir. Yalnız dış görünüşü gösterir. Henüz basılıp denenmedi.

![genel](render_34_on.png)
![stand](render_stand.png)
![burun](render_yakin_burun.png)
![motor](render_yakin_motor.png)
![kuyruk](render_yakin_kuyruk.png)

## Hizmette olduğunun kaynağı

İlk Faz-2 teslimatı Şubat 2021'de yapıldı. Resmî bir SSB sayfası bulunamadı.

- https://www.donanimhaber.com/t129-atak-faz-2-helikopterin-ilk-teslimati-yapildi--130240
- https://www.turkgun.com/gundem/tusastan-jandarmaya-yeni-atak-faz-ii-teslimati/158998

Bu maketin dış görünüşü, fotoğraflarla doğrulanan T129 ATAK'tır. Faz-2'ye özgü hiçbir dış fark görülemedi ve bakılan fotoğrafların hiçbirinin Faz-2 olduğu doğrulanamadı. Haberlerde sayılan lazer ve radar ikaz alıcılarının dışarıda nerede durduğu bilinmediği için eklenmediler.

## Ölçü

| | Gerçek | Maket |
|---|---|---|
| Ana rotor çapı | 11,90 m | 165 mm |
| Yükseklik (rotor göbeği) | 3,40 m | 47,9 mm |
| Rotorlar dahil boy | 14,54 m | 205 mm (palalar dönerken), namludan kuyruk rotoruna 202 mm |

Ölçüler TUSAŞ ürün sayfasındandır (https://www.tusas.com/en/product/t129-atak). Gövde kesitleri, kanatçık açıklığı (3,7 m), kuyruk rotoru çapı (2,34 m) ve diğer her şey fotoğraflardan oranlandı. Stand tabanı 176 x 46 x 8,5 mm, yazı sol yandadır.

## Parçalar

| Dosya (renksiz_STL) | Parça | Tablaya gelen yüz |
|---|---|---|
| 1_govde_sol | sol gövde yarısı | kesim yüzü |
| 2_govde_sag | sağ gövde yarısı | kesim yüzü |
| 3_govde_kamalari | iki hizalama kaması | düz yüz |
| 4_ana_rotor | 5 palalı ana rotor | alt yüz |
| 5_kuyruk_rotoru | 4 palalı kuyruk rotoru | gövdeye bakan yüz |
| 6_yatay_kuyruk | yatay kuyruğun iki yarısı | alt yüz |
| 7_kanatcik_sol, 8_kanatcik_sag | kanatçık, roket podu ve dört tüplü lançer | arka yüz (dik durur) |
| 9_ana_takim | iki ana iniş takımı | dış yüz |
| 10_stand_tabani | taban | alt yüz |

Parçalar STL içinde baskı yönünde durur, döndürmeyin.

## Baskı

- FDM, 0,4 mm nozül, 0,12 mm katman, destek yok. Dilimleme denemesi 2 duvar ve %15 dolgu ile yapıldı.
- Gövde yarıları 193,5 mm uzunluğundadır. A1 mini tablasına 45 derece çapraz sığar, Ender-3 V3 SE'ye düz sığar.
- Ana rotor 151 x 159 mm, tek parçadır.
- Kanatçıklar dik basıldığı için ve ana takımlarla kuyruk rotoru küçük oldukları için kenar eteği (brim) kullanın.
- Namlular, kuyruk altındaki anten çubuğu ve pala uçları incedir, parçayı tabladan alırken dikkat edin.

## Geçmeler

Pim ve dillerin yanlarında 0,13 mm boşluk vardır. Sıkı gelirse hafifçe zımparalayın.

| Geçme | Kesit (mm) | Derinlik |
|---|---|---|
| ön kama | 3,4 x 3,4, tek köşe pahlı | her yarıda 2,4 |
| arka kama | 2,6 x 4,6, tek köşe pahlı | her yarıda 2,4 |
| kanatçık dili | sol 6,0 x 1,7, sağ 5,0 x 2,1 | 4,0 |
| yatay kuyruk dili | sol 3,4 x 1,3 (önde), sağ 4,0 x 0,9 (arkada) | 1,35 |
| takım dikmesi | sol 2,6 x 3,2, sağ 3,2 x 2,6 | 3,2 |
| takım kolu | D, 1,65 x 1,9 | 3,0 |
| ana rotor mili | yuvarlak 3,2, delik 3,52 | 3,0 |
| kuyruk rotoru mili | yuvarlak 2,0, delik 2,3 | 1,9 |

İki rotor yuvarlak mile oturur ve elle döner. Yapıştırmayın.

## Montaj sırası

1. Kamaları sol gövde yarısına takın.
2. Sağ yarıyı kapatıp yapıştırın.
3. Yatay kuyruğun yarılarını kuyruk yanlarındaki yuvalara yapıştırın. Uç levhaları yukarı bakar. Sol dil önde, sağ dil arkadadır, ters tarafa girmez.
4. Kanatçıkları gövde yanlarına takın.
5. Ana iniş takımlarını alttan yanlara takın.
6. Kuyruk rotorunu soldaki mile, ana rotoru üstteki mile geçirin.
7. Helikopteri standdaki üç tekerlek yuvasına oturtun.

![parçalar](render_parcalar.png)
![geçmeler](render_montaj.png)

## Gövde yazıları

"TÜRK KARA KUVVETLERİ" iki yanda 0,3 mm kabartmadır, çizgileri yaklaşık 0,4 mm'dir. "TEHLİKE" harfleri basılamayacak kadar küçük olduğu için yalnız renkli dosyalarda boyadır, ok da öyle. Ok, sağ yan fotoğraflarındaki gibi kuyruk rotorunu gösterir. Sol yan için aynı yön kullanıldı.

## Yalnız renkli dosyalarda

Üç renkli kamuflaj, siyah top tareti, mühimmat oluğu ve rotorlar, koyu camlar, silecek izleri, bayrak, "TÜRK KARA KUVVETLERİ" yazısının rengi, "TEHLİKE" oku ve yazısı. Firma logosu yoktur. Fotoğraflarda okunur bir kuyruk numarası görülmediği için numara konmadı.

## Emin olunmayanlar

- Faz-2'ye özgü algılayıcı, pod ve antenler eklenmedi.
- Sol yandaki S biçimli mühimmat kanalı ve körüklü oluk yalnız solda yapıldı. Sağ yanda fotoğraflarda görülmüyor.
- Kuyruk rotorunun tarafı (sol) fotoğraflardan çıkarıldı. Bir yerden sergi karesi ters izlenim veriyor.
- Üstten düz bir fotoğraf bulunamadı. Gövde ve motor genişlikleri, kanatçık ve yatay kuyruk açıklığı önden ve eğik karelerden göz kararıdır.
- Motorların arasındaki ve egzoz borularının altındaki dolgu, baskıda destek gerekmesin diye eklendi. Gerçeğinde orası daha boştur.
- Namlular üç yerine yan görünüşteki iki çubuk olarak yapıldı.
- Kuyruk altındaki uzun anten ortaya alındı.
- Roket podu ve lançer yalnız dış biçimdir. Kanat ucundaki mercekli kutunun ne olduğu bilinmiyor.
- Kapı menteşeleri, kulplar, ızgaralar, motor kaportası ek yerleri, rotor göbeği bağlantıları ve takım basamağı fotoğraflardakine benzetildi, yerleri ve boyları göz kararıdır.
- Panel çizgileri, perçin sıraları ve kamuflaj lekelerinin sınırları temsilidir. Kamuflaj iki yanda aynıdır.
- Ana palaların durağan sarkması yapılmadı.

## Fotoğraf kaynakları

Wikimedia Commons, "T129 ATAK" araması. En çok yararlanılanlar:

- 2022-03-09 PAF T129.jpg
- TAI, P2, T-129A ATAK (44235030172).jpg
- T129 ATAK (48098302262).jpg
- TAI Agusta Westland T129 ATAK Turkish Army Teknofest2023 (1).jpg
- TAIAgustaWestland T129 ATAK TurkishArmy Teknofest2021 (2), (3), (4).jpg
- T129 Atak at IDEX2023.jpg
- T129 ATAK 9, 16, 26.jpg

## Yeniden üretme

    python atak.py .
    blender --background --factory-startup --python atak_blender.py -- .

Python için `manifold3d` ve `numpy` gerekir. Yazılar Windows'taki Arial Bold'dan alınır.

## Lisans

Kod MIT (LICENSE), modeller ve görseller CC BY 4.0 (LICENSE-MODELS).
