import pandas as pd
import folium
import webbrowser
import os

# === 1. Chemin du fichier CSV ===
csv_path = r"C:\atlas_amal\info\classeur11.csv"

# === 2. Lecture du CSV ===
data = pd.read_csv(csv_path, encoding='utf-8', sep=';')

# Nettoyage des noms de colonnes
data.columns = data.columns.str.strip()

# === 3. Nettoyage des coordonnées (espace invisible \xa0 + espaces normaux) ===
for col in ['x', 'y', 'X', 'Y']:
    if col in data.columns:
        data[col] = (
            data[col]
            .astype(str)
            .str.replace('\xa0', '', regex=False)  # supprime espace insécable
            .str.strip()
        )

# Détection automatique colonnes X/Y
col_x = 'x' if 'x' in data.columns else 'X'
col_y = 'y' if 'y' in data.columns else 'Y'

print("Colonnes X/Y utilisées :", col_x, col_y)

# === 4. Création de la carte ===
m = folium.Map(location=[34.0, 9.0], zoom_start=7, tiles="OpenStreetMap")

# === 5. Ajout des points ===
for i, row in data.iterrows():
    try:
        lat = float(row[col_y].replace(',', '.'))
        lon = float(row[col_x].replace(',', '.'))

        popup_content = f"""
        <div style="direction: rtl; text-align: right; font-family: 'Arial';">
        <b>المدخل:</b> {row.get('المدخل', '')}<br>
        <b>الكتابة الصّوتيّة:</b> {row.get('الكتابة الصّوتيّة', '')}<br>
        <b>المحور:</b> {row.get('المحور', '')}<br>
        <b>الموقع/المواقع الجغرافي(ة):</b> {row.get('الموقع/المواقع الجغرافي(ة)', '')}<br>
        <b>الدلالة:</b> {row.get('الدلالة', '')}<br><br>
        """

        # === IMAGE ===
        if pd.notna(row.get('صورة')) and str(row['صورة']).strip() != "":
            image_path = str(row['صورة']).strip()

            # Convertir chemin local Windows -> URL
            if not (image_path.startswith('http') or image_path.startswith('file:')):
                image_path = 'file:///' + os.path.abspath(image_path).replace('\\', '/')

            popup_content += f"""
            <b>📷 صورة :</b><br>
            <img src="{image_path}" width="230"><br><br>
            """

        # === AUDIO LOCAL (nouveau) ===
        if pd.notna(row.get('تسجيل صوتي')) and str(row['تسجيل صوتي']).strip() != "":
            audio_path = str(row['تسجيل صوتي']).strip()

            # Convertir chemin local Windows -> URL
            if not (audio_path.startswith('http') or audio_path.startswith('file:')):
                audio_path = 'file:///' + os.path.abspath(audio_path).replace('\\', '/')

            popup_content += f"""
            <b>🔊 التسجيل الصوتي :</b><br>
            <audio controls style="width: 230px;">
                <source src="{audio_path}" type="audio/mpeg">
                متصفحك لا يدعم تشغيل الصوت.
            </audio><br><br>
            """

        # === VIDEO ===
        if pd.notna(row.get('فيديو')) and str(row['فيديو']).strip() != "":
            video_path = str(row['فيديو']).strip()

            if not (video_path.startswith('http') or video_path.startswith('file:')):
                video_path = 'file:///' + os.path.abspath(video_path).replace('\\', '/')

            popup_content += f"""
            <b>🎥 فيديو :</b><br>
            <video width="250" controls>
                <source src="{video_path}" type="video/mp4">
            </video><br>
            """

        popup_content += "</div>"

        # Ajouter le marqueur
        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_content, max_width=350),
            icon=folium.Icon(color='blue', icon='info-sign')
        ).add_to(m)

    except Exception as e:
        print(f"⚠️ Erreur ligne {i}: {e}")

# === 6. Sauvegarde de la carte ===
output_html = r"C:\atlas_amal\info\carte_interactive.html"
m.save(output_html)

# === 7. Ouvrir la carte ===
webbrowser.open('file://' + os.path.realpath(output_html))

print("✅ Carte générée avec succès :", output_html)
