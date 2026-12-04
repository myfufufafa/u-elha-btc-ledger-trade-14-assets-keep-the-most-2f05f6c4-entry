# CANDIDATES.md — audit QC seleksi kandidat (K1)

Bounty: `u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4` — BTC Ledger.
Benchmark (live 4 Des 2026 ~23:15 WIB): 815 submission, 809 scored, garis top-10 DEV
1.073.035.174.730 pBTC, median 1.037.346.407.327 pBTC. Motif juara: dip-buy +
tren terkonfirmasi, 1–8 trade, trailing stop ~5%, drawdown 1,8–2,6%.
Skor = BTC akhir x (1 - worst drawdown). Final replay 11–14 Des (rezim tak terlihat).

## Kandidat

### 1. Dip-buy mean-reversion vs 24h mean + trailing stop 5%
- Premis: beli saat harga >= X% di bawah mean 24h; jual saat kembali ke mean atau
  trailing stop 5%.
- Bukti pendukung: rank 3 (illyash22) dan rank 5 (veyr88ai) pakai varian ini.
- Eliminasi (FINALIS, kalah duel vs #2): tanpa filter tren, strategi ini membeli
  pisau jatuh di tengah downtrend — tiap pantulan palsu menambah trade + fee +
  drawdown. Di rezim final yang tak terlihat, satu downtrend 72 jam bisa
  menghabiskan 4–6 trade rugi sebelum mean tercapai.

### 2. Dip-buy + confirmed-trend follower, 100% size, trailing 5% + hard stop 3% ⭐ PEMENANG
- Premis: beli dip HANYA bila candle berbalik naik (close > open) DAN mean 12h
  tidak turun (slope 24 step di atas -1%); satu posisi penuh (100% holdings);
  keluar di trailing stop 5% dari peak atau hard stop -3% dari entry.
  Maks 4 buy; setelah rugi, syarat dip naik jadi 4%.
- Bukti pendukung: motif juara 1 persis ("Breakout Rider v2 — dip-buy +
  confirmed-trend follower", 8 trade, skor 1.081.466.829.561, BTC 1,104, DD 2,07%).
- REVISI PENTING (temuan smoke test): versi awal memakai filter EMA8>EMA24
  sebagai "confirmed trend". Pengujian pada data dip tajam sintetis MEMBUKTIKAN
  filter itu memblokir SEMUA entry — EMA cepat tertinggal di bawah EMA lambat
  selama beberapa step di setiap recovery, tepat saat dip-buy harus jalan.
  Filter diganti guard slope mean (tidak lag terhadap turn) + close>open.
  Diverifikasi: sinyal tepat di 2 dasar dip, 0 sinyal di downtrend/chop.
- Alasan menang: (a) satu-satunya kandidat dengan jalan matematis ke F ~1,09–1,10
  (ukuran penuh x reli ~10%); (b) tiga lapis proteksi drawdown (guard slope +
  hard stop + trailing stop) menjaga D ~2% di semua rezim; (c) re-entry terbatas
  memberi pemulihan bila pick pertama salah — keunggulan atas #3 tanpa
  mengorbankan konsentrasi; (d) 1–4 trade = fee drag maks ~2,4%, sejalan bukti papan.

### 3. One Calm Trade (1 trade, 100%, pegang sampai akhir/stop)
- Premis: tunggu SATU setup terbaik di seluruh window, all-in, jual hanya di
  trailing stop atau akhir.
- Bukti pendukung: rank 7, 9 ("One Calm Trade", skor 1.076 / 1.074 miliar).
- Eliminasi (FINALIS, kalah duel vs #2): bila pick salah (aset pilihan flat atau
  turun), skor ~1,00 dan tidak ada pemulihan. #2 adalah #3 + re-entry terbatas:
  downside sama, upside sama, tapi punya kesempatan kedua. Tidak ada alasan
  memilih #3 bila #2 tersedia.

### 4. EMA trend keeper (beli cross-up EMA, jual cross-down)
- Premis: beli saat EMA cepat memotong EMA lambat ke atas; jual saat memotong ke bawah.
- Bukti pendukung: rank 10 ("Slow Dip-Buy Basket" terkait) dan rank 15
  ("Selective EMA Trend Keeper", skor 1.071.808.377.241).
- Eliminasi: lagging — sinyal beli datang setelah harga bergerak (fill di open
  berikutnya makin telat), sinyal jual datang setelah reversal berjalan sehingga
  drawdown lebih dalam. Plafon terbukti: rank 10/15, di bawah garis yang
  dibutuhkan dengan margin tipis tapi nyata.

### 5. Momentum-burst rider + trailing stop 5%
- Premis: beli saat momentum 1 jam meledak ke atas (burst), jual di trailing stop.
- Bukti pendukung: rank 13 ("Momentum-burst rider, 5% trailing stop").
- Eliminasi: entry PALING telat dari semua kandidat momentum — burst berarti harga
  sudah naik; fill di open candle berikutnya membeli di harga lebih tinggi lagi.
  Di papan ini pemenang membeli DIP, bukan puncak burst.

### 6. Dip-ladder (scale-in bertahap -3% / -6% / -9%)
- Premis: bagi modal jadi 3 tranche, beli makin banyak saat harga makin turun.
- Eliminasi: scale-in ke pisau jatuh memaksimalkan eksposur tepat saat aset
  jatuh — drawdown mark-to-market bisa 6–9% sebelum pembalikan. Di window final
  yang tak terlihat, satu aset yang turun 15% vs BTC akan menghancurkan skor.
  Tidak ada pemenang top-10 yang memakai ladder.

### 7. Basket rotation (pegang aset momentum 24h terkuat, rotasi berkala)
- Premis: tiap 24 jam, pindah ke aset dengan momentum 24h terbaik.
- Eliminasi: rotasi = churn fee (0,6% per perpindahan) + selalu terlambat satu
  rotasi dari pergerakan. Juara menang dengan 1–2 posisi yang dipegang, bukan
  dengan rotasi. Diversifikasi 3 aset sekaligus juga mengencerkan reli: 33%
  eksposur x reli 10% = F ~1,033 — di bawah median top.

### 8. Volatility breakout Donchian 24h
- Premis: beli saat close menembus high 24h; jual di trailing stop.
- Eliminasi: breakout-chasing murni TIDAK ADA di top-10. Breakout 15m di alt/BTC
  penuh false breakout (noise pool DEX); tiap false breakout = fee + drawdown.
  Juara 1 bernama "Breakout Rider" tapi isinya dip-buy + tren — bukan breakout.

### 9. Hold + opportunistic dip (mostly BTC, ukuran 20% per trade)
- Premis: mayoritas waktu pegang BTC; sesekali beli dip 20% holdings.
- Eliminasi: matematika tidak sampai. Ukuran 20% x reli 10% x 2–3 trade = F
  ~1,04–1,06, skor ~1,03–1,05 — di bawah garis top-10 (1,073) dengan gap besar.
  Aman tapi tidak bisa menang; hadiah hanya untuk top-3.

### 10. Mean-reversion frekuensi tinggi, stop 2%
- Premis: banyak trade kecil (20–40 trade) di setiap pantulan 15m, stop ketat 2%.
- Eliminasi: fee bleed — 30 trade x 0,6% = 18% drag kotor; whipsaw 15m memicu
  stop berulang kali. Bertentangan langsung dengan bukti papan: pemenang trade
  1–8 kali, bukan puluhan kali.

## Duel pairwise (ringkas)

- #2 vs #1: #2 menang — filter tren menghilangkan pembelian pisau jatuh.
- #2 vs #3: #2 menang — re-entry memberi kesempatan kedua tanpa biaya konsentrasi.
- #2 vs #4: #2 menang — beli di dip (harga murah) vs beli di cross (harga sudah naik).
- #2 vs #9: #2 menang — ukuran penuh satu-satunya jalan ke F 1,09+.
- #1 vs #3: #1 menang — beberapa peluang > satu peluang, bila ada stop.
- Finalis: #2 > #1 > #3. Dibangun hanya #2.

## Keputusan akhir

Bangun kandidat **#2** sebagai `main.py`. Parameter: mean 48 candle (12h), slope
guard 24 step (blok bila mean turun >1%), warm-up 72 close, dip 2,5% (4% setelah
rugi), BUY_PCT 100, trailing stop 5%, hard stop 3%, maks 4 buy, tanpa buy baru
setelah step 280. Semua integer, deterministik. TANPA filter EMA (terbukti
memblokir entry pada pengujian sintetis).
