from flask import Flask, request, jsonify
from queue_manager import queue_manager
from downloader import downloader


app = Flask(__name__)


@app.route('/download', methods=['POST'])
def download():
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "Body JSON requerido"}), 400
    
    url = data.get('url')
    folder = data.get('folder')
    format = data.get('format', 'best')
    
    if format not in ('best', 'worst', 'audio_only', 'audio_optimized'):
        return jsonify({"error": "Format invalido. Opciones: best, worst, audio_only, audio_optimized"}), 400
    
    if not url:
        return jsonify({"error": "URL es requerida"}), 400
    
    if not folder:
        return jsonify({"error": "Folder es requerido"}), 400
    
    task = queue_manager.add_task(url, folder, format)
    status = queue_manager.get_status()
    
    if status['active'] == task.id:
        return jsonify({
            "id": task.id,
            "status": "processing",
            "message": "Processing started"
        }), 200
    else:
        return jsonify({
            "id": task.id,
            "status": "pending",
            "message": "Added to queue"
        }), 200


@app.route('/status', methods=['GET'])
def status():
    return jsonify(queue_manager.get_status()), 200


@app.route('/queue/<task_id>', methods=['DELETE'])
def remove_from_queue(task_id):
    removed = queue_manager.remove_task(task_id)
    
    if removed:
        return jsonify({"message": "Tarea eliminada"}), 200
    else:
        return jsonify({"error": "Tarea no encontrada o en procesamiento"}), 404


def process_task(task):
    success, message = downloader.download(task.url, task.folder, task.format)
    
    if success:
        task.status = "completed"
    else:
        task.status = "failed"
        task.error = message


queue_manager.set_task_complete_callback(process_task)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
