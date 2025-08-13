from flask import Flask, request, jsonify, render_template_string
from cryptography.fernet import Fernet
import hmac
import hashlib
import base64
import os

app = Flask(__name__)

ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY')
SIGNING_KEY = os.getenv('SIGNING_KEY')

if not ENCRYPTION_KEY:
    ENCRYPTION_KEY = Fernet.generate_key()
if not SIGNING_KEY:
    SIGNING_KEY = base64.urlsafe_b64encode(os.urandom(32))

fernet = Fernet(ENCRYPTION_KEY)

HTML_UI = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Crypto Service API UI Lengkap</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: #fff;
            margin: 0;
            padding: 20px;
            max-width: 600px;
            margin-left: auto;
            margin-right: auto;
        }
        h1 {
            text-align: center;
            margin-bottom: 30px;
        }
        label, select, textarea {
            display: block;
            width: 100%;
            margin-top: 10px;
            font-size: 16px;
        }
        textarea {
            height: 100px;
            border-radius: 5px;
            border: 2px solid #fff;
            padding: 10px;
            box-sizing: border-box;
            resize: vertical;
            background-color: #252b62;
            color: white;
            outline: none;
        }
        textarea:focus {
            border-color: #ff6a00;
            background-color: #313a89;
        }
        select {
            border-radius: 5px;
            border: 2px solid #fff;
            padding: 8px;
            background-color: #252b62;
            color: white;
            outline: none;
        }
        select:focus {
            border-color: #ff6a00;
        }
        button {
            margin-top: 15px;
            background: #ff6a00;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            color: white;
            font-weight: bold;
            cursor: pointer;
            transition: background 0.3s ease;
        }
        button:hover {
            background: #ee4400;
        }
        .output {
            margin-top: 15px;
            background: rgba(255,255,255,0.1);
            padding: 10px;
            border-radius: 5px;
            white-space: pre-wrap;
            min-height: 40px;
        }
    </style>
</head>
<body>
    <h1>Crypto Service API</h1>
    <label for="menu">Pilih Menu:</label>
    <select id="menu" onchange="showInput()">
        <option value="">-- Pilih Aksi --</option>
        <option value="encrypt">Enkripsi</option>
        <option value="decrypt">Dekripsi</option>
        <option value="sign">Tandatangani</option>
        <option value="verify">Verifikasi Tanda Tangan</option>
    </select>

    <div id="input-section" style="margin-top:20px; display:none;">
        <label id="label1" for="input1"></label>
        <textarea id="input1" placeholder="Masukkan data di sini..."></textarea>
        <label id="label2" for="input2" style="display:none; margin-top:10px;"></label>
        <textarea id="input2" style="display:none;" placeholder="Masukkan signature di sini..."></textarea>
        <button onclick="sendRequest()">Kirim</button>
    </div>

    <div class="output" id="output"></div>

<script>
function showInput() {
    const menu = document.getElementById('menu').value;
    const inputSection = document.getElementById('input-section');
    const label1 = document.getElementById('label1');
    const input1 = document.getElementById('input1');
    const label2 = document.getElementById('label2');
    const input2 = document.getElementById('input2');
    const output = document.getElementById('output');

    input1.value = '';
    input2.value = '';
    output.textContent = '';

    if (!menu) {
        inputSection.style.display = 'none';
        label2.style.display = 'none';
        input2.style.display = 'none';
        return;
    }

    inputSection.style.display = 'block';

    if (menu === 'encrypt') {
        label1.textContent = 'Masukkan data yang ingin dienkripsi:';
        label2.style.display = 'none';
        input2.style.display = 'none';
    } else if (menu === 'decrypt') {
        label1.textContent = 'Masukkan data terenkripsi (base64) yang ingin didekripsi:';
        label2.style.display = 'none';
        input2.style.display = 'none';
    } else if (menu === 'sign') {
        label1.textContent = 'Masukkan data yang ingin ditandatangani:';
        label2.style.display = 'none';
        input2.style.display = 'none';
    } else if (menu === 'verify') {
        label1.textContent = 'Masukkan data asli:';
        label2.textContent = 'Masukkan signature (base64):';
        label2.style.display = 'block';
        input2.style.display = 'block';
    }
}

async function sendRequest() {
    const menu = document.getElementById('menu').value;
    const input1 = document.getElementById('input1').value.trim();
    const input2 = document.getElementById('input2').value.trim();
    const output = document.getElementById('output');

    output.textContent = '';

    if (!menu) {
        output.textContent = 'Silakan pilih menu terlebih dahulu.';
        return;
    }

    if (!input1 || (menu === 'verify' && !input2)) {
        output.textContent = 'Silakan isi semua input yang diperlukan.';
        return;
    }

    let url = '';
    let body = {};

    if (menu === 'encrypt') {
        url = '/encrypt';
        body = { data: input1 };
    } else if (menu === 'decrypt') {
        url = '/decrypt';
        body = { data: input1 };
    } else if (menu === 'sign') {
        url = '/sign';
        body = { data: input1 };
    } else if (menu === 'verify') {
        url = '/verify';
        body = { data: input1, signature: input2 };
    }

    output.textContent = 'Memproses...';

    try {
        const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });
        const json = await res.json();

        if (res.ok) {
            if (menu === 'encrypt') {
                output.textContent = 'Hasil enkripsi:\\n' + json.encrypted;
            } else if (menu === 'decrypt') {
                output.textContent = 'Hasil dekripsi:\\n' + json.decrypted;
            } else if (menu === 'sign') {
                output.textContent = 'Signature:\\n' + json.signature;
            } else if (menu === 'verify') {
                output.textContent = json.valid ? 'Signature VALID' : 'Signature TIDAK VALID';
            }
        } else {
            output.textContent = 'Error: ' + (json.error || 'Terjadi kesalahan');
        }
    } catch (err) {
        output.textContent = 'Terjadi kesalahan: ' + err.message;
    }
}
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_UI)

@app.route('/encrypt', methods=['POST'])
def encrypt():
    if not request.is_json:
        return jsonify({"error": "Mohon kirim body dalam format JSON"}), 400
    content = request.get_json()
    data = content.get('data')
    if not data:
        return jsonify({"error": "Field 'data' diperlukan"}), 400
    encrypted = fernet.encrypt(data.encode()).decode()
    return jsonify({"encrypted": encrypted})

@app.route('/decrypt', methods=['POST'])
def decrypt():
    if not request.is_json:
        return jsonify({"error": "Mohon kirim body dalam format JSON"}), 400
    content = request.get_json()
    data = content.get('data')
    if not data:
        return jsonify({"error": "Field 'data' diperlukan"}), 400
    try:
        decrypted_bytes = fernet.decrypt(data.encode())
        decrypted_text = decrypted_bytes.decode()
    except Exception:
        return jsonify({"error": "Data terenkripsi tidak valid atau gagal didekripsi"}), 400
    return jsonify({"decrypted": decrypted_text})

@app.route('/sign', methods=['POST'])
def sign():
    if not request.is_json:
        return jsonify({"error": "Mohon kirim body dalam format JSON"}), 400
    content = request.get_json()
    data = content.get('data')
    if not data:
        return jsonify({"error": "Field 'data' diperlukan"}), 400
    signature = hmac.new(base64.urlsafe_b64decode(SIGNING_KEY), data.encode(), hashlib.sha256).digest()
    signature_b64 = base64.urlsafe_b64encode(signature).decode()
    return jsonify({"signature": signature_b64})

@app.route('/verify', methods=['POST'])
def verify():
    if not request.is_json:
        return jsonify({"error": "Mohon kirim body dalam format JSON"}), 400
    content = request.get_json()
    data = content.get('data')
    signature_b64 = content.get('signature')
    if not data or not signature_b64:
        return jsonify({"error": "Field 'data' dan 'signature' diperlukan"}), 400
    try:
        signature = base64.urlsafe_b64decode(signature_b64)
    except Exception:
        return jsonify({"error": "Signature tidak valid (base64 decode error)"}), 400
    expected_signature = hmac.new(base64.urlsafe_b64decode(SIGNING_KEY), data.encode(), hashlib.sha256).digest()
    valid = hmac.compare_digest(signature, expected_signature)
    return jsonify({"valid": valid})