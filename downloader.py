import os
import yt_dlp


FORMAT_OPTIONS = {
    'best': 'bestvideo+bestaudio/best',
    'worst': 'worstvideo+worstaudio/worst',
    'audio_only': 'bestaudio/best',
    'audio_optimized': 'bestaudio[ext=m4a][filesize<50M]',
}


class VideoDownloader:
    def download(self, url: str, folder: str, format: str = 'best') -> tuple[bool, str]:
        if not os.path.exists(folder):
            try:
                os.makedirs(folder, exist_ok=True)
            except OSError as e:
                return False, f"No se pudo crear la carpeta: {e}"

        format_str = FORMAT_OPTIONS.get(format, FORMAT_OPTIONS['best'])

        opts = {
            'format': format_str,
            'quiet': False,
            'no_warnings': False,
        }

        if format in ('audio_only', 'audio_optimized'):
            opts['merge_output_format'] = 'm4a/mp3/webm'
        else:
            opts['merge_output_format'] = 'mp4'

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
