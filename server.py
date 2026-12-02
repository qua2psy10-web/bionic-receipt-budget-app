from flask import Flask, send_from_directory, request, jsonify
import os
import shutil
import json
from datetime import datetime

app = Flask(__name__)

# アップロードフォルダ作成
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

@app.route('/upload', methods=['POST'])
def upload_file():
    # JSON 応答関数
    def json_response(data, status=200):
        return jsonify(data), status
    
    # ファイルがない場合のエラー
    if 'files' not in request.files:
        return json_response({'status': 'error', 'message': 'ファイルが指定されていません'}, 400)
    
    files = request.files['files']
    
    receipts = []
    receipt_num = 0
    
    for file in files:
        if file.filename == '':
            continue
            
        receipt_num += 1
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"receipt_{timestamp}_{receipt_num}{os.path.splitext(file.filename)[1]}"
        
        # 画像を保存
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(save_path)
        
        # データ生成（実際には OCR で処理）
        receipt_data = {
            'receiptId': f"RE-{receipt_num}-{timestamp}",
            'imageSrc': f"/uploads/{filename}",
            'text': '',  # OCR で取得
            'amount': receipt_num * 1000,  # 仮の金額
            'date': datetime.now().isoformat(),
            'category': f'雑財{receipt_num % 6}'  # カテゴリ
        }
        
        receipts.append(receipt_data)
    
    return json_response({'status': 'success', 'receipts': receipts}, 200)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=False)