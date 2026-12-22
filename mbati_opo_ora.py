import html
import math
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs



def hitung_hpp(nama_menu, harga_bahan, biaya_operasional,
               target_margin, diskon_opening):
    '''Menghitung HPP, harga jual, margin aktual, dan kategorinya.'''
    hpp = harga_bahan + biaya_operasional
    harga_saran = math.ceil(round(hpp / (1 - target_margin / 100), 6))
    harga_jual_final = round(harga_saran * (1 - diskon_opening / 100))
    if harga_jual_final == 0:
        margin_aktual = -100.0   
    else:
        margin_aktual = round((harga_jual_final - hpp) / harga_jual_final * 100, 2)

    if margin_aktual < 0:
        kategori, warna = 'Rugi', 'merah'
        arti = 'Harga jual di bawah HPP, setiap porsi terjual justru menambah kerugian.'
    elif margin_aktual < target_margin:
        kategori, warna = 'Tipis', 'kuning'
        arti = 'Masih untung, tetapi belum mencapai target margin pemilik.'
    else:
        kategori, warna = 'Sehat', 'hijau'
        arti = 'Target margin tercapai, harga aman untuk dijual.'

    return {
        'nama_menu': nama_menu, 'harga_bahan': harga_bahan,
        'biaya_operasional': biaya_operasional, 'target_margin': target_margin,
        'diskon_opening': diskon_opening, 'hpp': hpp,
        'harga_saran': harga_saran, 'harga_jual_final': harga_jual_final,
        'margin_aktual': margin_aktual, 'kategori': kategori,
        'arti': arti, 'warna': warna,
    }


def rupiah(nilai):
    '''Format angka menjadi Rupiah, contoh: Rp12.000'''
    return 'Rp' + f'{int(round(nilai)):,}'.replace(',', '.')


def persen(nilai):
    '''Format persentase dengan koma Indonesia, contoh: 33,33%'''
    return f'{nilai:.2f}'.replace('.', ',') + '%'



def ke_angka(teks):
    '''Mengubah teks menjadi angka. "8.000" dibaca delapan ribu.'''
    teks = teks.strip()
    if re.fullmatch(r'-?\d{1,3}(\.\d{3})+(,\d+)?', teks):
        teks = teks.replace('.', '')          
    nilai = float(teks.replace(',', '.'))
    if not math.isfinite(nilai):              
        raise ValueError
    return nilai


def validasi(data):
    pesan = []

    def baca(kunci, label, maksimum=None):
        try:
            nilai = ke_angka(data.get(kunci, ''))
        except ValueError:
            pesan.append(f'{label} harus berupa angka.')
            return None
        if maksimum is None and nilai < 0:
            pesan.append(f'{label} tidak boleh negatif.')
        elif maksimum is not None and not 0 <= nilai <= maksimum:
            pesan.append(f'{label} harus di antara 0 sampai {maksimum}%.')
        return nilai

    hb = baca('harga_bahan', 'Harga bahan')
    bo = baca('biaya_operasional', 'Biaya operasional')
    tm = baca('target_margin', 'Target margin', 99)
    ds = baca('diskon_opening', 'Diskon grand opening', 99)
    if hb is not None and bo is not None and hb + bo == 0:
        pesan.append('Total HPP harus lebih dari 0.')
    nama = data.get('nama_menu', '').strip()
    if nama == '':
        pesan.append('Nama menu wajib diisi.')
    return pesan, nama, hb, bo, tm, ds



riwayat = []



CSS = '''
* { margin:0; padding:0; box-sizing:border-box; font-family:'Poppins',sans-serif; }
body { min-height:100vh; padding:30px 15px; color:#f5e9dc;
  background:linear-gradient(135deg,#1a0f0a 0%,#3b2314 55%,#5a3a1e 100%); }
.container { max-width:960px; margin:0 auto; }
header { text-align:center; margin-bottom:30px; animation:muncul .8s ease; }
header .logo { font-size:52px; display:inline-block; animation:goyang 3s ease-in-out infinite; }
header h1 { font-size:34px; font-weight:800; color:transparent;
  background:linear-gradient(90deg,#f7c873,#e08e3c); -webkit-background-clip:text; background-clip:text; }
header p { color:#c9a87f; margin-top:6px; }
@keyframes goyang { 0%,100%{transform:rotate(-6deg)} 50%{transform:rotate(6deg)} }
@keyframes muncul { from{opacity:0; transform:translateY(20px)} to{opacity:1; transform:none} }
.kartu { background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.12); border-radius:20px;
  padding:28px; backdrop-filter:blur(10px); box-shadow:0 15px 40px rgba(0,0,0,.45); animation:muncul .8s ease; }
.form-grid { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
@media (max-width:640px) { .form-grid { grid-template-columns:1fr; } }
label { display:block; font-size:14px; color:#e8cfa8; margin-bottom:6px; font-weight:600; }
input[type=text] { width:100%; padding:12px 14px; border-radius:12px; border:1px solid rgba(255,255,255,.2);
  background:rgba(0,0,0,.3); color:#fff; font-size:15px; transition:.25s; }
input:focus { outline:none; border-color:#e08e3c; box-shadow:0 0 0 3px rgba(224,142,60,.25); }
.slider-row { display:flex; align-items:center; gap:14px; padding-top:4px; }
input[type=range] { flex:1; accent-color:#e08e3c; cursor:pointer; height:44px; }
.slider-val { min-width:64px; text-align:center; font-weight:700; background:#e08e3c; color:#1a0f0a;
  border-radius:10px; padding:6px 8px; }
.preview { margin-top:18px; padding:14px 16px; border-radius:12px; font-size:14px; color:#f7c873;
  background:rgba(224,142,60,.12); border:1px dashed rgba(224,142,60,.5); }
button { margin-top:24px; width:100%; padding:15px; border:none; border-radius:14px; cursor:pointer;
  font-size:17px; font-weight:700; color:#2b1a0e; transition:.25s; letter-spacing:.5px;
  background:linear-gradient(90deg,#f7c873,#e08e3c); }
button:hover { transform:translateY(-3px); box-shadow:0 10px 25px rgba(224,142,60,.4); }
.alert-error { background:rgba(220,60,60,.15); border:1px solid rgba(255,90,90,.5); color:#ffb3b3;
  padding:16px 20px; border-radius:14px; margin-top:24px; animation:muncul .5s ease; }
.hasil-kartu { margin-top:26px; padding:26px; border-radius:20px; border:1px solid; animation:muncul .6s ease; }
.hasil-kartu.hijau { background:rgba(46,160,80,.13); border-color:rgba(90,220,130,.5); }
.hasil-kartu.kuning { background:rgba(230,180,40,.13); border-color:rgba(250,210,90,.5); }
.hasil-kartu.merah { background:rgba(220,60,60,.13); border-color:rgba(255,100,100,.5); }
.hasil-header { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; }
.menu-nama { font-size:22px; font-weight:700; }
.badge { padding:7px 18px; border-radius:999px; font-weight:700; font-size:14px; }
.badge.hijau { background:#2ea050; color:#fff; box-shadow:0 0 18px rgba(60,220,120,.6); }
.badge.kuning { background:#e0a428; color:#2b1a0e; box-shadow:0 0 18px rgba(240,200,80,.6); }
.badge.merah { background:#d33f3f; color:#fff; box-shadow:0 0 18px rgba(255,90,90,.6); }
.badge.kecil { padding:4px 12px; font-size:12px; box-shadow:none; }
.arti { color:#d9c3a5; font-size:14px; margin:10px 0 18px; }
.grid-hasil { display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:14px; }
.item { background:rgba(0,0,0,.28); border-radius:14px; padding:14px; }
.item span { display:block; font-size:12px; color:#c9a87f; margin-bottom:4px; }
.item b { font-size:19px; }
.item.highlight { background:rgba(224,142,60,.22); border:1px solid rgba(224,142,60,.5); }
.langkah { margin-top:18px; font-size:14px; }
.langkah summary { cursor:pointer; color:#f7c873; font-weight:600; }
.langkah ol { margin:12px 0 0 20px; color:#e8d5bd; line-height:1.9; }
.riwayat { margin-top:30px; overflow-x:auto; }
.riwayat h3 { color:#f7c873; margin-bottom:14px; }
table { width:100%; border-collapse:collapse; font-size:14px; }
th, td { padding:10px 12px; text-align:left; border-bottom:1px solid rgba(255,255,255,.1); }
th { color:#c9a87f; font-weight:600; }
footer { text-align:center; margin-top:36px; color:#a3855f; font-size:13px; }
'''

JS = r'''
function angka(id) {
    let t = document.getElementById(id).value.trim();
    if (/^-?\d{1,3}(\.\d{3})+(,\d+)?$/.test(t)) t = t.replace(/\./g, '');
    let v = Number(t.replace(',', '.'));
    return isFinite(v) ? v : NaN;
}
function formatRp(n) {
    return 'Rp' + Math.round(n).toLocaleString('id-ID');
}
function updatePreview() {
    let hb = angka('hb'), bo = angka('bo'), tm = angka('tm'), ds = angka('ds');
    let hpp = hb + bo;
    let kotak = document.getElementById('preview');
    if (!(hb >= 0 && bo >= 0 && hpp > 0 && tm >= 0 && tm <= 99)) {
        kotak.textContent = '💡 Isi form dengan benar, pratinjau harga akan muncul di sini.';
        return;
    }
    let saran = Math.ceil(Number((hpp / (1 - tm / 100)).toFixed(6)));
    let akhir = Math.round(saran * (1 - ds / 100));
    let margin = akhir > 0 ? (akhir - hpp) / akhir * 100 : -100;
    kotak.innerHTML = '💡 Pratinjau → HPP: <b>' + formatRp(hpp) + '</b> · Harga saran: <b>' +
        formatRp(saran) + '</b> · Harga final (diskon ' + ds + '%): <b>' + formatRp(akhir) +
        '</b> · Margin: <b>' + margin.toFixed(2).replace('.', ',') + '%</b>';
}
['hb','bo','tm','ds'].forEach(function(id) {
    document.getElementById(id).addEventListener('input', updatePreview);
});
updatePreview();
'''


def buat_hasil(hasil, error):
    if error:
        daftar = '<br>'.join(f'• {html.escape(p)}' for p in error)
        return f'<div class="alert-error">⚠️ <b>Periksa input Anda:</b><br>{daftar}</div>'
    if not hasil:
        return ''
    w = hasil['warna']
    cabang = {
        'Rugi': 'margin_aktual &lt; 0 → Rugi',
        'Tipis': 'margin_aktual &lt; target_margin → Tipis',
        'Sehat': 'margin_aktual ≥ target_margin → Sehat',
    }[hasil['kategori']]
    hpp = rupiah(hasil['hpp'])
    saran = rupiah(hasil['harga_saran'])
    akhir = rupiah(hasil['harga_jual_final'])
    margin = persen(hasil['margin_aktual'])
    return f'''
    <div class="hasil-kartu {w}">
      <div class="hasil-header">
        <span class="menu-nama">{html.escape(hasil['nama_menu'])}</span>
        <span class="badge {w}">{hasil['kategori']}</span>
      </div>
      <p class="arti">{hasil['arti']}</p>
      <div class="grid-hasil">
        <div class="item"><span>HPP per porsi</span><b>{hpp}</b></div>
        <div class="item"><span>Harga jual saran</span><b>{saran}</b></div>
        <div class="item highlight"><span>Harga jual final</span><b>{akhir}</b></div>
        <div class="item"><span>Margin aktual</span><b>{margin}</b></div>
      </div>
      <details class="langkah">
        <summary>📋 Lihat langkah perhitungan</summary>
        <ol>
          <li>hpp = {rupiah(hasil['harga_bahan'])} + {rupiah(hasil['biaya_operasional'])} = <b>{hpp}</b></li>
          <li>harga_saran = {hpp} / (1 − {hasil['target_margin']:g}/100), dibulatkan ke atas = <b>{saran}</b></li>
          <li>harga_jual_final = {saran} × (1 − {hasil['diskon_opening']:g}/100) = <b>{akhir}</b></li>
          <li>margin_aktual = ({akhir} − {hpp}) / {akhir} × 100 = <b>{margin}</b></li>
          <li>Percabangan: {cabang}</li>
        </ol>
      </details>
    </div>'''


def buat_riwayat():
    if not riwayat:
        return ''
    baris = ''
    for r in reversed(riwayat[-10:]):
        baris += f'''<tr><td>{html.escape(r['nama_menu'])}</td><td>{rupiah(r['hpp'])}</td>
            <td>{rupiah(r['harga_jual_final'])}</td><td>{persen(r['margin_aktual'])}</td>
            <td><span class="badge kecil {r['warna']}">{r['kategori']}</span></td></tr>'''
    return f'''
    <div class="riwayat">
      <h3>🕘 Riwayat Perhitungan</h3>
      <table>
        <thead><tr><th>Menu</th><th>HPP</th><th>Harga Final</th><th>Margin</th><th>Kategori</th></tr></thead>
        <tbody>{baris}</tbody>
      </table>
    </div>'''


def buat_halaman(hasil=None, error=None, form=None):
    awal = {'nama_menu': '', 'harga_bahan': '', 'biaya_operasional': '',
            'target_margin': '40', 'diskon_opening': '0'}
    awal.update(form or {})
    f = {k: html.escape(v) for k, v in awal.items()}

    return f'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Mbati Opo Ora — Penentu HPP Coffee Shop</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<div class="container">
  <header>
    <div class="logo">☕</div>
    <h1>Mbati Opo Ora</h1>
    <p>Penentu HPP &amp; Harga Jual Menu — Siap Grand Opening!</p>
  </header>
  <div class="kartu">
    <form method="POST" action="/">
      <div class="form-grid">
        <div style="grid-column:1/-1">
          <label>📝 Nama Menu</label>
          <input type="text" name="nama_menu" value="{f['nama_menu']}" placeholder="cth: Kopi Susu Gula Aren" required>
        </div>
        <div>
          <label>🥛 Harga Bahan per Porsi (Rp)</label>
          <input type="text" name="harga_bahan" id="hb" value="{f['harga_bahan']}" placeholder="cth: 8000" required>
        </div>
        <div>
          <label>⚡ Biaya Operasional per Porsi (Rp)</label>
          <input type="text" name="biaya_operasional" id="bo" value="{f['biaya_operasional']}" placeholder="cth: 4000" required>
        </div>
        <div>
          <label>🎯 Target Margin (%)</label>
          <input type="text" name="target_margin" id="tm" value="{f['target_margin']}" required>
        </div>
        <div>
          <label>🎉 Diskon Grand Opening (%)</label>
          <div class="slider-row">
            <input type="range" name="diskon_opening" id="ds" min="0" max="99" value="{f['diskon_opening']}"
                   oninput="document.getElementById('dsv').textContent=this.value+'%'">
            <span class="slider-val" id="dsv">{f['diskon_opening']}%</span>
          </div>
        </div>
      </div>
      <div class="preview" id="preview"></div>
      <button type="submit">🚀 HITUNG SEKARANG</button>
    </form>
  </div>
  {buat_hasil(hasil, error)}
  {buat_riwayat()}
  <footer>© 2026 Muhammad Albani · 73010260112 · UTS Pemrograman Dasar · UIN Salatiga</footer>
</div>
<script>{JS}</script>
</body>
</html>'''

class MbatiHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._kirim(200, buat_halaman())

    def do_POST(self):
        panjang = int(self.headers.get('Content-Length', 0))
        data = parse_qs(self.rfile.read(panjang).decode('utf-8'), keep_blank_values=True)
        data = {k: v[0] for k, v in data.items()}

        pesan, nama, hb, bo, tm, ds = validasi(data)
        if pesan:
            self._kirim(200, buat_halaman(error=pesan, form=data))
            return

        hasil = hitung_hpp(nama, hb, bo, tm, ds)
        riwayat.append(hasil)
        self._kirim(200, buat_halaman(hasil=hasil, form=data))

    def _kirim(self, kode, isi):
        body = isi.encode('utf-8')
        self.send_response(kode)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  


if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 5000), MbatiHandler)
    print('=' * 55)
    print('  ☕  MBATI OPO ORA sedang berjalan!')
    print('  👉  Buka browser di:  http://localhost:5000')
    print('  ⛔  Tekan Ctrl+C untuk berhenti.')
    print('=' * 55)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
        print('Server dihentikan. Sampai jumpa! 👋')