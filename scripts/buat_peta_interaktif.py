"""Buat peta interaktif mandiri dari dataset proyek."""
from pathlib import Path
import html
import json

import folium
from folium.plugins import Fullscreen, Search
from branca.element import Element, MacroElement, Template
import geopandas as gpd
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics.pairwise import haversine_distances


def buat_peta(mode="jenis", nama_output="peta_interaktif.html"):
    if mode not in {"jenis", "penduduk", "target", "buffer", "cluster4", "cluster6"}:
        raise ValueError("Mode peta tidak dikenal")
    root = Path(__file__).resolve().parents[1]
    data = pd.read_excel(root / "data/Data Lokasi Halte.xlsx")
    titik = gpd.GeoDataFrame(data, geometry=gpd.points_from_xy(data.Long, data.Lat), crs=4326)
    kota = gpd.read_file(root / "data/jakarta-simplified-topo.json")
    kota = kota.set_crs(4326) if kota.crs is None else kota.to_crs(4326)
    penduduk = pd.read_csv(root / "data/Jumlah Penduduk Jakarta 2023.csv", sep=";", encoding="utf-8-sig")
    normal = lambda s: s.astype(str).str.strip().str.replace(r"\s+", " ", regex=True).str.casefold()
    kota["kunci"] = normal(kota.kabkot)
    penduduk["kunci"] = normal(penduduk.KabKota)
    kota = kota.merge(penduduk[["kunci", "Jumlah Penduduk"]], on="kunci", validate="one_to_one")
    spasial = gpd.sjoin(titik, kota[["kabkot", "geometry"]], how="left", predicate="within")
    titik["Kota pada peta"] = spasial.kabkot.reindex(titik.index).fillna("Di luar poligon")
    jarak = haversine_distances(np.radians(titik[["Lat", "Long"]]))
    for n in [4, 6]:
        titik[f"Cluster {n}"] = AgglomerativeClustering(n_clusters=n, linkage="average", metric="precomputed").fit_predict(jarak)
    target = titik[(titik.Tipe.str.casefold() == "halte") & (titik.Out == 1) & (titik.Transit == 0)].copy()
    buffer = target.to_crs(32748)
    buffer.geometry = buffer.geometry.buffer(500)
    buffer = buffer.to_crs(4326)

    m = folium.Map(location=[-6.22, 106.83], tiles=None, zoom_start=11,
                   control_scale=True, prefer_canvas=False, zoom_control=False)
    folium.TileLayer("OpenStreetMap", name="Standar · jalan & tempat", max_zoom=19).add_to(m)
    folium.TileLayer("Esri.WorldImagery", name="Satelit · citra Esri", max_zoom=19, show=False).add_to(m)
    # Batas berupa garis agar informasi jalan tetap terlihat
    from branca.colormap import linear
    skala_penduduk = linear.YlOrRd_09.scale(kota["Jumlah Penduduk"].min(), kota["Jumlah Penduduk"].max())
    wilayah = folium.FeatureGroup(name="Batas kota & penduduk 2023", show=True)
    folium.GeoJson(json.loads(kota[["kabkot", "Jumlah Penduduk", "geometry"]].to_json()),
        style_function=lambda f: {"color": "#475569", "weight": 2,
            "fillColor": skala_penduduk(f["properties"]["Jumlah Penduduk"]),
            "fillOpacity": .65 if mode == "penduduk" else 0},
        highlight_function=lambda f: {"weight": 4, "color": "#0072b2", "fillOpacity": .08},
        tooltip=folium.GeoJsonTooltip(fields=["kabkot", "Jumlah Penduduk"],
            aliases=["Kota", "Penduduk 2023 (jiwa)"], localize=True, sticky=False)).add_to(wilayah)
    wilayah.add_to(m)
    nama_kota = folium.FeatureGroup(name="Nama wilayah", show=True)
    for _, r in kota.iterrows():
        p = r.geometry.representative_point()
        isi = html.escape(r.kabkot)
        if mode == "penduduk":
            isi += "<br>" + f"{r['Jumlah Penduduk']:,} jiwa".replace(",", ".")
        folium.Marker([p.y, p.x], icon=folium.DivIcon(class_name="city-label",
            html=f'<span>{isi}</span>', icon_size=(150, 40), icon_anchor=(75, 11))).add_to(nama_kota)
    nama_kota.add_to(m)

    # Satu lapisan titik aktif pada satu waktu
    jenis = folium.FeatureGroup(name="Jenis: Halte / Bus Stop", show=mode == "jenis")
    cluster4 = folium.FeatureGroup(name="Zonasi: 4 cluster", show=mode == "cluster4")
    cluster6 = folium.FeatureGroup(name="Zonasi: 6 cluster", show=mode == "cluster6")
    target_layer = folium.FeatureGroup(name="Target minimarket · 16 halte", show=mode in {"target", "buffer"})
    label_layer = folium.FeatureGroup(name="Nama halte & rute · mulai zoom 14", show=mode != "penduduk")
    daftar_label = []
    palet4 = {0: "#d55e00", 1: "#0072b2", 2: "#009e73", 3: "#cc79a7"}
    palet6 = {0: "#0072b2", 1: "#e69f00", 2: "#009e73", 3: "#cc79a7", 4: "#d55e00", 5: "#6f4e7c"}

    def popup(r):
        urutan = np.argsort(jarak[r.name])
        tetangga = [i for i in urutan if i != r.name][:3]
        sekitar = "".join(
            f'<li>{html.escape(str(titik.iloc[i]["Nama Halte"]))} '
            f'({jarak[r.name, i] * 6371:.2f} km)</li>' for i in tetangga)
        if r.name in target.index:
            alasan = "Target utama: jenis Halte, Out=1 dan Transit=0."
        else:
            alasan = "Tidak masuk target utama: " + "; ".join(
                alasan for gagal, alasan in [
                    (r.Tipe.casefold() != "halte", "jenis Bus Stop"),
                    (r.Out != 1, "Out bukan 1"),
                    (r.Transit != 0, "termasuk titik transit")
                ] if gagal) + "."

        fields = [("Rute", r.Rute), ("Jenis", r.Tipe), ("Lokasi sumber", r.Lokasi),
                  ("Kota pada peta", r["Kota pada peta"]), ("Latitude", f"{r.Lat:.6f}"),
                  ("Longitude", f"{r.Long:.6f}"), ("Sering masuk (In)", "Ya" if r.In == 1 else "Tidak"),
                  ("Sering keluar (Out)", "Ya" if r.Out == 1 else "Tidak"),
                  ("Sering transit", "Ya" if r.Transit == 1 else "Tidak"),
                  ("Cluster 4 / 6", f"{r['Cluster 4']} / {r['Cluster 6']}"),
                  ("Target minimarket", "Ya" if r.name in target.index else "Tidak")]
        rows = "".join(f'<tr><th>{html.escape(str(k))}</th><td>{html.escape(str(v))}</td></tr>' for k, v in fields)
        return folium.Popup(f'<div class="stop-card"><h3>{html.escape(r["Nama Halte"])}</h3><table>{rows}</table>'
                            f'<p>{html.escape(alasan)}</p><h4>Tiga titik terdekat</h4><ol>{sekitar}</ol>'
                            '<p>Jarak Haversine, bukan jarak berjalan. Indikator 0/1 bukan jumlah penumpang. Tahun data halte belum tercantum.</p></div>', max_width=370)

    for _, r in titik.iterrows():
        loc = [r.Lat, r.Long]
        tip = f'<strong>{html.escape(r["Nama Halte"])}</strong><br>Rute: {html.escape(str(r.Rute))}<br>{html.escape(r.Tipe)}'
        for layer, warna in [(jenis, "#0072b2" if r.Tipe == "Halte" else "#d55e00"),
                              (cluster4, palet4[r["Cluster 4"]]), (cluster6, palet6[r["Cluster 6"]])]:
            folium.CircleMarker(loc, radius=6, color="white", weight=1.3, fill=True,
                                fill_color=warna, fill_opacity=.95, tooltip=tip,
                                popup=popup(r)).add_to(layer)
        if r.name in target.index:
            folium.CircleMarker(loc, radius=8, color="white", weight=2, fill=True,
                                fill_color="#0072b2", fill_opacity=1, tooltip=tip, popup=popup(r)).add_to(target_layer)
        teks_label = f'<span>{html.escape(r["Nama Halte"])}<small>Rute: {html.escape(str(r.Rute))}</small></span>'
        marker_label = folium.Marker(loc, icon=folium.DivIcon(class_name="stop-label",
            html=teks_label, icon_size=(220, 36), icon_anchor=(-9, 12)), interactive=False)
        marker_label.add_to(label_layer)
        daftar_label.append((marker_label.get_name(), r.name in target.index))
    for layer in [jenis, cluster4, cluster6, target_layer, label_layer]:
        layer.add_to(m)

    zona = folium.FeatureGroup(name="Buffer target · radius 500 meter", show=mode == "buffer")
    folium.GeoJson(json.loads(buffer[["Nama Halte", "geometry"]].to_json()),
        style_function=lambda f: {"color": "#0072b2", "weight": 1.3, "fillColor": "#56b4e9", "fillOpacity": .25},
        tooltip=folium.GeoJsonTooltip(fields=["Nama Halte"], aliases=["Buffer 500 m dari"])).add_to(zona)
    zona.add_to(m)
    # Indeks pencarian tetap tersedia pada setiap mode titik
    pencarian = folium.GeoJson(json.loads(titik[["Nama Halte", "Rute", "Tipe", "geometry"]].to_json()),
        name="Indeks pencarian", control=False,
        marker=folium.CircleMarker(radius=0, opacity=0, fill_opacity=0))
    pencarian.add_to(m)
    recherche = Search(pencarian, search_label="Nama Halte", placeholder="Cari nama halte…", collapsed=False,
                       search_zoom=16, position="topleft", marker=False)
    recherche.add_to(m)
    Fullscreen(position="topleft", title="Layar penuh", title_cancel="Tutup layar penuh").add_to(m)
    folium.LayerControl(position="topright", collapsed=False).add_to(m)
    bounds = buffer.total_bounds if mode in {"target", "buffer"} else kota.total_bounds if mode == "penduduk" else titik.total_bounds
    m.fit_bounds([[bounds[1]-.015, bounds[0]-.015], [bounds[3]+.015, bounds[2]+.015]])

    m.get_root().header.add_child(Element('''
    <title>Peta Interaktif Halte Busway Jakarta</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
    .leaflet-container{font-family:Segoe UI,Arial,sans-serif;background:#e8eef1}
    .city-label span{font-size:12px;font-weight:700;color:#334155;white-space:nowrap;text-shadow:0 1px 3px white,1px 0 3px white,-1px 0 3px white}
    .stop-label span{font-size:11px;color:#172554;font-weight:600;white-space:nowrap;background:#fffffff0;border-radius:4px;padding:2px 5px;box-shadow:0 1px 4px #0002}
    .stop-label span{display:inline-block}.stop-label small{display:block;font-size:10px;color:#475569;font-weight:400}
    .stop-label{pointer-events:none!important}
    .names-hidden .stop-label{display:none!important}
    .stop-card h3{font-size:16px;margin:0 0 10px;color:#0f172a}
    .stop-card table{font-size:12px;width:100%;border-collapse:collapse}
    .stop-card th{text-align:left;color:#475569;font-weight:500;padding:4px 10px 4px 0}
    .stop-card td{padding:4px 0}.stop-card tr{border-bottom:1px solid #eef2f6}
    .stop-card p{font-size:11px!important;color:#64748b;margin:10px 0 0!important}
    .map-panel{background:#fffefb;box-shadow:0 2px 12px #0f172a24;border:1px solid #e2e8f0;border-radius:12px;padding:14px 16px;max-width:340px;color:#0f172a}
    .map-panel{max-height:48vh;overflow:auto;width:320px}
    .map-panel summary{cursor:pointer;font-size:12px;font-weight:700;margin:8px 0}
    .city-stats{font-size:11px;width:100%;border-collapse:collapse}.city-stats th,.city-stats td{padding:5px;border-bottom:1px solid #e2e8f0;text-align:left}
    .map-panel h1{font-size:18px;margin:0 0 5px;line-height:1.25}
    .map-panel p{font-size:12px;margin:5px 0;line-height:1.5}
    .map-panel small{display:block;color:#64748b;font-size:11px;line-height:1.45}
    .legend-row{font-size:12px;margin:5px 0}.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px}
    .home-button{background:white;border:0;padding:8px 10px;border-radius:4px;cursor:pointer;font-weight:600}
    .leaflet-control-layers{border:1px solid #dbe3eb!important;border-radius:10px!important;padding:10px!important}
    @media(max-width:650px){.map-panel{max-width:225px;padding:10px}.map-panel h1{font-size:15px}.map-panel small{font-size:10px}.leaflet-control-layers{max-width:210px;max-height:32vh;overflow:auto}.city-label span{font-size:10px}}
    </style>'''))

    nama_map = m.get_name()
    legend4 = "".join(f'<div class="legend-row"><i class="dot" style="background:{palet4[c]}"></i>Cluster {c} · {int((titik["Cluster 4"] == c).sum())} titik</div>' for c in palet4)
    legend6 = "".join(f'<div class="legend-row"><i class="dot" style="background:{palet6[c]}"></i>Cluster {c} · {int((titik["Cluster 6"] == c).sum())} titik</div>' for c in palet6)
    legends = {jenis.get_name(): '<div class="legend-row"><i class="dot" style="background:#0072b2"></i>Halte · 60</div><div class="legend-row"><i class="dot" style="background:#d55e00"></i>Bus Stop · 39</div>',
               cluster4.get_name(): legend4, cluster6.get_name(): legend6,
               target_layer.get_name(): '<div class="legend-row"><i class="dot" style="background:#0072b2"></i>16 halte · Out=1, Transit=0</div>'}
    # Ringkasan berasal dari dataset yang sama dengan titik pada peta.
    for layer, jumlah in [(cluster4, 4), (cluster6, 6)]:
        kolom_cluster = f"Cluster {jumlah}"
        palet = palet4 if jumlah == 4 else palet6
        legends[layer.get_name()] = '<b>Zonasi geografis: ' + str(jumlah) + ' cluster</b>'
        for c in palet:
            grup = titik[titik[kolom_cluster] == c]
            kota_anggota = ", ".join(f"{k.replace('Jakarta ', '')} ({v})" for k,v in grup["Kota pada peta"].value_counts().items())
            contoh = ", ".join(grup["Nama Halte"].head(3))
            legends[layer.get_name()] += (
                f'<div class="legend-row"><i class="dot" style="background:{palet[c]}"></i>'
                f'<b>Cluster {c}: {len(grup)} titik</b><br><small>{html.escape(kota_anggota)}'
                f'<br>Contoh: {html.escape(contoh)}</small></div>')
        legends[layer.get_name()] += '<small>Average linkage + Haversine. Kelompok berdasarkan kedekatan; warna bukan peringkat.</small>'
    total_penduduk = int(kota["Jumlah Penduduk"].sum())
    jumlah_kota = titik.groupby("Kota pada peta").size()
    tabel_kota = '<table class="city-stats"><tr><th>Kota</th><th>Titik</th><th>Penduduk 2023</th></tr>'
    for _, r in kota.sort_values("kabkot").iterrows():
        tabel_kota += (f'<tr><td>{html.escape(r.kabkot.replace("Jakarta ", ""))}</td>'
                       f'<td>{jumlah_kota.get(r.kabkot, 0)}</td><td>{int(r["Jumlah Penduduk"]):,}</td></tr>')
    tabel_kota += '</table><small>Jumlah titik mengikuti posisi pada poligon; penduduk bukan jumlah pengguna halte.</small>'
    legends[target_layer.get_name()] += (
        '<p>Seleksi: Halte + Out=1 + Transit=0. '
        'Target ini merupakan kandidat lokasi minimarket untuk peninjauan lanjutan.</p>'
        '<small>Buffer: radius lurus 500 m, bukan jangkauan berjalan. '
        'Belum memperhitungkan volume penumpang, pesaing, atau kondisi tapak.</small>')
    judul_mode = {jenis.get_name(): "Persebaran halte dan bus stop",
                  cluster4.get_name(): "Zonasi empat cluster",
                  cluster6.get_name(): "Zonasi enam cluster",
                  target_layer.get_name(): "Kandidat minimarket",
                  "penduduk": "Jumlah penduduk Jakarta 2023"}
    script = ''' 
    const map = MAP;
    const modes = MODES;
    const legends = LEGENDS;
    const stopLabels = STOPLABELS;
    const info = L.control({position:'bottomleft'});
    info.onAdd = function(){
      const el=L.DomUtil.create('div','map-panel');
      el.innerHTML='<h1>Halte Busway · Jakarta</h1><p>99 titik · 5 kota administrasi</p><details open><summary id="mode-title">Informasi peta</summary><div id="mode-legend"></div></details><details><summary>Ringkasan per kota</summary>CITYTABLE</details><p>Klik titik untuk detail. Cari halte di kiri atas.<br>Zoom 14+ untuk nama halte. Pilih layer di kanan atas.</p><small>Penduduk: 2023. Tahun data halte/batas belum tercantum.<br>Buffer: jarak lurus 500 m. Peta dasar daring memerlukan internet.<br>Rute bus dan lalu lintas langsung belum tersedia.</small>';
      L.DomEvent.disableClickPropagation(el);L.DomEvent.disableScrollPropagation(el);return el;
    };info.addTo(map);
    function legend(layer){document.getElementById('mode-legend').innerHTML=legends[layer]||'Tidak ada layer titik aktif. Pilih layer di kanan atas.';document.getElementById('mode-title').textContent=MODETITLES[layer]||'Informasi peta';}
    legend(INITIAL);
    SEARCH.on('search:locationfound',function(){if(!map.hasLayer(modes[0].layer))map.addLayer(modes[0].layer);});
    map.on('overlayadd', function(e){
      const chosen=modes.find(x=>x.layer===e.layer);
      if(chosen){modes.forEach(x=>{if(x.layer!==e.layer && map.hasLayer(x.layer))map.removeLayer(x.layer)});legend(chosen.name);labels();}
    });
    map.on('overlayremove',function(e){if(modes.some(x=>x.layer===e.layer)&&!modes.some(x=>map.hasLayer(x.layer)))legend('');});
    function labels(){map.getContainer().classList.toggle('names-hidden',map.getZoom()<14);stopLabels.forEach(x=>x.layer.setOpacity(map.hasLayer(modes[3].layer)&&!x.target?0:1));}
    map.on('zoomend',labels);labels();
    const home=L.control({position:'topleft'});
    home.onAdd=function(){const b=L.DomUtil.create('button','home-button');b.textContent='↩ Semua titik';b.title='Kembali ke cakupan seluruh data';L.DomEvent.disableClickPropagation(b);L.DomEvent.on(b,'click',()=>map.fitBounds(BOUNDS));return b;};home.addTo(map);
    L.control.zoom({position:'bottomright'}).addTo(map);
    '''
    modes = "[" + ",".join('{name:'+json.dumps(x.get_name())+',layer:'+x.get_name()+'}' for x in [jenis, cluster4, cluster6, target_layer]) + "]"
    initial = {"jenis": jenis, "cluster4": cluster4, "cluster6": cluster6, "target": target_layer, "buffer": target_layer}.get(mode)
    legends["penduduk"] = '<p><b>Penduduk 2023 (jiwa)</b><br>Warna kuning → merah: jumlah rendah → tinggi.<br>Jumlah penduduk, bukan kepadatan.</p>' + f'<p>Total lima kota: <b>{total_penduduk:,} jiwa</b></p><small>Kepulauan Seribu tidak tercakup. Rincian tersedia pada ringkasan per kota dan tooltip wilayah.</small>'
    label_js = "[" + ",".join('{layer:'+name+',target:'+str(target).lower()+'}' for name, target in daftar_label) + "]"
    script = script.replace("MAP", nama_map).replace("SEARCH", recherche.get_name()).replace("MODES", modes).replace("LEGENDS", json.dumps(legends)).replace("STOPLABELS", label_js).replace("INITIAL", json.dumps(initial.get_name() if initial else "penduduk")).replace("BOUNDS", json.dumps([[bounds[1]-.015, bounds[0]-.015], [bounds[3]+.015, bounds[2]+.015]]))
    script = script.replace("MODETITLES", json.dumps(judul_mode)).replace("CITYTABLE", tabel_kota.replace("'", "&#39;"))
    interaksi = MacroElement()
    interaksi._template = Template("{% macro script(this, kwargs) %}" + script + "{% endmacro %}")
    interaksi.add_to(m)
    output = root / "visualisasi" / nama_output
    m.save(str(output))
    print(f"Peta tersimpan: {output.name} | {len(titik)} titik, {len(target)} target, {len(buffer)} buffer")
    return output


if __name__ == "__main__":
    buat_peta()
