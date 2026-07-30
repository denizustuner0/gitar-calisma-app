import streamlit as st
import yt_dlp
from moviepy.video.io.VideoFileClip import VideoFileClip
import subprocess
import imageio_ffmpeg
import os

st.set_page_config(page_title="Gitar Antrenman Asistanı", page_icon="🎸")
st.title("🎸 Gitar Antrenman Asistanı")
st.write("YouTube linkini yapıştır, videoyu izleyip aralığı seç ve yavaşlat!")

# 1. Önce linki alıyoruz
video_linki = st.text_input("YouTube Linki:", placeholder="https://www.youtube.com/...")

# YENİ ÖZELLİK: Eğer link girildiyse, butona basmadan önce videoyu önizlet
if video_linki:
    st.video(video_linki)
    st.info("👆 Videoyu buradan izleyip kesmek istediğin saniyeleri belirleyebilirsin.")

# 2. Ayarları alıyoruz
col1, col2 = st.columns(2)
with col1:
    baslangic = st.number_input("Başlangıç Saniyesi", min_value=0, value=10)
with col2:
    bitis = st.number_input("Bitiş Saniyesi", min_value=1, value=25)
    
hiz_orani = st.slider("Hız Ayarı (1.0 = Normal, 0.5 = Yarı Hız)", min_value=0.25, max_value=1.0, value=0.5, step=0.05)

# 3. İşlem Butonu
if st.button("🚀 İşlemi Başlat"):
    if not video_linki:
        st.error("Kirvem önce bir link yapıştır!")
    else:
        with st.status("İşlemler yapılıyor, beklemedeyiz...", expanded=True) as durum:
            
            st.write("1/3: Video indiriliyor...")
            if os.path.exists("ana_video.mp4"): os.remove("ana_video.mp4")
            
            ayarlar = {
    'format': 'best', 
    'outtmpl': 'ana_video.mp4',
    'extractor_args': {'youtube': ['player_client=android']}, # YouTube'u Android telefon olduğumuza inandırıyoruz
    'nocheckcertificate': True # Güvenlik duvarı takılmalarını önlüyoruz
}
            with yt_dlp.YoutubeDL(ayarlar) as ydl:
                ydl.download([video_linki])
                
            st.write("2/3: Video seçilen aralıktan kesiliyor...")
            video = VideoFileClip("ana_video.mp4")
            kesilmis_parca = video.subclipped(baslangic, bitis)
            kesilmis_parca.write_videofile("kesik_video.mp4", codec="libx264", audio_codec="aac", logger=None)
            video.close()
            
            st.write("3/3: Nota korunarak hız ayarlanıyor...")
            ffmpeg_yolu = imageio_ffmpeg.get_ffmpeg_exe()
            video_carpani = 1 / hiz_orani 
            
            komut = [
                ffmpeg_yolu, "-y", "-i", "kesik_video.mp4",
                "-filter_complex", f"[0:v]setpts={video_carpani}*PTS[v];[0:a]atempo={hiz_orani}[a]",
                "-map", "[v]", "-map", "[a]", "final_video.mp4"
            ]
            subprocess.run(komut, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            durum.update(label="İşlem Tamamlandı!", state="complete", expanded=False)
        
        st.success("İşte videon hazır!")
        st.video("final_video.mp4")
