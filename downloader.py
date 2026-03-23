import os
import yt_dlp


class VideoDownloader:
    def __init__(self):
        self.ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
            'quiet': False,
            'no_warnings': False,
        }

    def download(self, url: str, folder: str) -> tuple[bool, str]:
        if not os.path.exists(folder):
            try:
                os.makedirs(folder, exist_ok=True)
            except OSError as e:
                return False, f"No se pudo crear la carpeta: {e}"

        opts = self.ydl_opts.copy()
        opts['outtmpl'] = os.path.join(folder, '%(title)s.%(ext)s')

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            return True, "Descarga completada"
        except yt_dlp.utils.DownloadError as e:
            return False, f"Error en la descarga: {e}"
        except Exception as e:
            return False, f"Error inesperado: {e}"


downloader = VideoDownloader()
