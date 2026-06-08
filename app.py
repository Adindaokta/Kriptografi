from flask import Flask, render_template, request, send_file
from PIL import Image
import io
import os

app = Flask(__name__)

# Fungsi untuk mengubah teks menjadi biner
def text_to_bin(text):
    return ''.join(format(ord(c), '08b') for c in text) + '1111111111111110' # Terminator pesan

# Fungsi untuk mengubah biner menjadi teks
def bin_to_text(binary_str):
    bytes_data = [binary_str[i:i+8] for i in range(0, len(binary_str), 8)]
    text = ""
    for byte in bytes_data:
        if byte == '11111111' or len(byte) < 8: # Berhenti jika ketemu terminator
            break
        text += chr(int(byte, 2))
    return text

# Fungsi Menyembunyikan Pesan (Encode)
def encode_image(img, message):
    binary_msg = text_to_bin(message)
    data_idx = 0
    
    # Ubah image ke mode RGB
    img = img.convert('RGB')
    pixels = img.load()
    
    for y in range(img.height):
        for x in range(img.width):
            r, g, b = pixels[x, y]
            
            # Modifikasi bit LSB pada R, G, dan B
            if data_idx < len(binary_msg):
                r = (r & ~1) | int(binary_msg[data_idx])
                data_idx += 1
            if data_idx < len(binary_msg):
                g = (g & ~1) | int(binary_msg[data_idx])
                data_idx += 1
            if data_idx < len(binary_msg):
                b = (b & ~1) | int(binary_msg[data_idx])
                data_idx += 1
                
            pixels[x, y] = (r, g, b)
            
            if data_idx >= len(binary_msg):
                return img
    return img

# Fungsi Membaca Pesan (Decode)
def decode_image(img):
    img = img.convert('RGB')
    pixels = img.load()
    
    binary_msg = ""
    for y in range(img.height):
        for x in range(img.width):
            r, g, b = pixels[x, y]
            binary_msg += str(r & 1)
            binary_msg += str(g & 1)
            binary_msg += str(b & 1)
            
            # Cek apakah ada terminator pesan kelipatan 8 bit
            if '1111111111111110' in binary_msg:
                terminator_idx = binary_msg.index('1111111111111110')
                return bin_to_text(binary_msg[:terminator_idx])
    return "Tidak ada pesan rahasia ditemukan."

@app.route('/', methods=['GET', 'POST'])
def index():
    msg_extracted = None
    show_comparison = False
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'encode':
            file = request.files['image']
            message = request.form.get('message')
            if file and message:
                img = Image.open(file.stream)
                stego_img = encode_image(img, message)
                
                # Simpan sementara untuk didownload/ditampilkan
                img_io = io.BytesIO()
                stego_img.save(img_io, 'PNG') # Harus PNG agar bit tidak rusak/terkompresi
                img_io.seek(0)
                
                # Untuk kebutuhan tugas, kita langsung tawarkan download gambar hasil stego
                return send_file(img_io, mimetype='image/png', as_attachment=True, download_name='stego_image.png')
                
        elif action == 'decode':
            file = request.files['image_stego']
            if file:
                img = Image.open(file.stream)
                msg_extracted = decode_image(img)
                
    return render_template('index.html', msg_extracted=msg_extracted)

if __name__ == '__main__':
    app.run(debug=True)